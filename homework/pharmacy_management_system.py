
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import date, timedelta

# DATABASE
db = sqlite3.connect("pharmacy.db")
cur = db.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS medicines (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT,
    price REAL NOT NULL,
    quantity INTEGER NOT NULL,
    expiry_date TEXT NOT NULL
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS sales (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    medicine_id INTEGER,
    medicine_name TEXT,
    quantity INTEGER,
    price REAL,
    total REAL,
    sale_date TEXT
)
""")

db.commit()

# MAIN WINDOW
root = tk.Tk()
root.title("Pharmacy Management System")
root.geometry("1100x700")
root.configure(bg="#eef2f7")

# COLORS
NAVY = "#172b4d"
BLUE = "#2878d0"
WHITE = "#ffffff"

# STYLE
style = ttk.Style()
style.theme_use("clam")
style.configure("Treeview", rowheight=30,
                font=("Arial", 10))
style.configure("Treeview.Heading",
                font=("Arial", 10, "bold"))
style.configure("TNotebook.Tab",
                padding=(15, 10),
                font=("Arial", 10, "bold"))

# HEADER
header = tk.Frame(root, bg=NAVY, height=65)
header.pack(fill="x")

tk.Label(
    header,
    text="💊 PHARMACY MANAGEMENT SYSTEM",
    font=("Arial", 20, "bold"),
    bg=NAVY,
    fg=WHITE
).pack(side="left", padx=25, pady=15)

# NOTEBOOK
notebook = ttk.Notebook(root)
notebook.pack(fill="both", expand=True, padx=15, pady=15)

dashboard = tk.Frame(notebook, bg="#eef2f7")
medicines_tab = tk.Frame(notebook, bg="#eef2f7")
sales_tab = tk.Frame(notebook, bg="#eef2f7")
expiry_tab = tk.Frame(notebook, bg="#eef2f7")

notebook.add(dashboard, text="Dashboard")
notebook.add(medicines_tab, text="Medicines")
notebook.add(sales_tab, text="Sales")
notebook.add(expiry_tab, text="Expiry Alerts")

# FUNCTIONS
def get_stats():
    cur.execute("SELECT COUNT(*) FROM medicines")
    total = cur.fetchone()[0]

    cur.execute("SELECT SUM(quantity) FROM medicines")
    stock = cur.fetchone()[0] or 0

    cur.execute("SELECT SUM(total) FROM sales")
    revenue = cur.fetchone()[0] or 0

    cur.execute("SELECT COUNT(*) FROM medicines WHERE quantity <= 10")
    low = cur.fetchone()[0]

    return total, stock, revenue, low


def refresh_dashboard():
    total, stock, revenue, low = get_stats()

    for widget in dashboard.winfo_children():
        if getattr(widget, "is_stat", False):
            widget.destroy()

    stats = [
        ("Total Medicines", total),
        ("Total Stock", stock),
        ("Total Sales", f"${revenue:.2f}"),
        ("Low Stock Items", low)
    ]

    for title, value in stats:
        card = tk.Frame(dashboard, bg=WHITE,
                        padx=25, pady=25)
        card.is_stat = True
        card.pack(side="left", padx=12, pady=30)

        tk.Label(card, text=title,
                 bg=WHITE, fg=NAVY,
                 font=("Arial", 12, "bold")).pack()

        tk.Label(card, text=value,
                 bg=WHITE, fg=BLUE,
                 font=("Arial", 24, "bold")).pack(pady=10)


def refresh_medicines():
    for item in medicine_table.get_children():
        medicine_table.delete(item)

    cur.execute("SELECT * FROM medicines")

    for row in cur.fetchall():
        medicine_table.insert("", "end", values=row)

    refresh_dashboard()
    refresh_expiry()


def refresh_expiry():
    for item in expiry_table.get_children():
        expiry_table.delete(item)

    today = date.today()
    warning = today + timedelta(days=30)

    cur.execute("SELECT * FROM medicines")

    for row in cur.fetchall():
        expiry = date.fromisoformat(row[5])

        if expiry < today:
            status = "EXPIRED"
        elif expiry <= warning:
            status = "EXPIRING SOON"
        else:
            continue

        expiry_table.insert(
            "", "end",
            values=(row[0], row[1], row[4], row[5], status)
        )


# MEDICINE FORM
tk.Label(medicines_tab, text="Medicine Management",
         bg="#eef2f7", fg=NAVY,
         font=("Arial", 18, "bold")).pack(pady=12)

form = tk.Frame(medicines_tab, bg=WHITE, padx=15, pady=15)
form.pack(fill="x", padx=15)

fields = ["Name", "Category", "Price",
          "Quantity", "Expiry (YYYY-MM-DD)"]

entries = {}

for i, field in enumerate(fields):
    tk.Label(form, text=field, bg=WHITE).grid(
        row=i // 3 * 2, column=i % 3,
        sticky="w", padx=10, pady=4
    )

    entry = tk.Entry(form, width=25)
    entry.grid(row=i // 3 * 2 + 1,
               column=i % 3, padx=10, pady=5)

    entries[field] = entry


def add_medicine():
    try:
        name = entries["Name"].get().strip()
        category = entries["Category"].get().strip()
        price = float(entries["Price"].get())
        quantity = int(entries["Quantity"].get())
        expiry = entries["Expiry (YYYY-MM-DD)"].get().strip()

        date.fromisoformat(expiry)

        if not name or price <= 0 or quantity < 0:
            raise ValueError("Invalid medicine information")

        cur.execute("""
        INSERT INTO medicines
        (name, category, price, quantity, expiry_date)
        VALUES (?, ?, ?, ?, ?)
        """, (name, category, price, quantity, expiry))

        db.commit()

        for entry in entries.values():
            entry.delete(0, tk.END)

        refresh_medicines()
        messagebox.showinfo("Success", "Medicine added!")

    except ValueError:
        messagebox.showerror(
            "Error",
            "Check your information and expiry date!"
        )


tk.Button(form, text="Add Medicine",
          bg=BLUE, fg=WHITE,
          command=add_medicine,
          padx=20).grid(row=4, column=1, pady=12)


# MEDICINE TABLE
medicine_table = ttk.Treeview(
    medicines_tab,
    columns=("ID", "Name", "Category", "Price",
             "Quantity", "Expiry"),
    show="headings"
)

for col in ("ID", "Name", "Category", "Price",
            "Quantity", "Expiry"):
    medicine_table.heading(col, text=col)
    medicine_table.column(col, width=130)

medicine_table.pack(fill="both", expand=True,
                    padx=15, pady=15)


# STOCK UPDATE
def restock():
    selected = medicine_table.selection()

    if not selected:
        messagebox.showwarning("Select", "Select a medicine!")
        return

    try:
        amount = int(restock_entry.get())

        if amount <= 0:
            raise ValueError()

        medicine_id = medicine_table.item(
            selected[0], "values"
        )[0]

        cur.execute("""
        UPDATE medicines
        SET quantity = quantity + ?
        WHERE id = ?
        """, (amount, medicine_id))

        db.commit()
        restock_entry.delete(0, tk.END)
        refresh_medicines()

        messagebox.showinfo("Success", "Stock updated!")

    except ValueError:
        messagebox.showerror("Error", "Enter a positive number!")


stock_frame = tk.Frame(medicines_tab, bg="#eef2f7")
stock_frame.pack(pady=5)

tk.Label(stock_frame, text="Restock Quantity:",
         bg="#eef2f7").pack(side="left", padx=5)

restock_entry = tk.Entry(stock_frame, width=10)
restock_entry.pack(side="left")

tk.Button(stock_frame, text="Update Stock",
          bg=NAVY, fg=WHITE,
          command=restock).pack(side="left", padx=10)


# SALES TAB
tk.Label(sales_tab, text="Medicine Sales",
         bg="#eef2f7", fg=NAVY,
         font=("Arial", 20, "bold")).pack(pady=25)

sale_frame = tk.Frame(sales_tab, bg=WHITE, padx=25, pady=25)
sale_frame.pack(pady=20)

tk.Label(sale_frame, text="Medicine ID:",
         bg=WHITE).grid(row=0, column=0, padx=10, pady=10)

sale_id = tk.Entry(sale_frame)
sale_id.grid(row=0, column=1)

tk.Label(sale_frame, text="Quantity:",
         bg=WHITE).grid(row=1, column=0, padx=10, pady=10)

sale_quantity = tk.Entry(sale_frame)
sale_quantity.grid(row=1, column=1)


def sell_medicine():
    try:
        mid = int(sale_id.get())
        qty = int(sale_quantity.get())

        if qty <= 0:
            raise ValueError()

        cur.execute("""
        SELECT name, price, quantity, expiry_date
        FROM medicines WHERE id = ?
        """, (mid,))

        medicine = cur.fetchone()

        if not medicine:
            messagebox.showerror("Error", "Medicine not found!")
            return

        name, price, stock, expiry = medicine

        if date.fromisoformat(expiry) <= date.today():
            messagebox.showerror("Expired", "Cannot sell expired medicine!")
            return

        if qty > stock:
            messagebox.showerror("Stock", "Not enough stock!")
            return

        total = price * qty

        cur.execute("""
        UPDATE medicines SET quantity = quantity - ?
        WHERE id = ?
        """, (qty, mid))

        cur.execute("""
        INSERT INTO sales
        (medicine_id, medicine_name, quantity,
         price, total, sale_date)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (mid, name, qty, price, total, str(date.today())))

        db.commit()

        messagebox.showinfo(
            "Sale Complete",
            f"Medicine: {name}\nQuantity: {qty}\nTotal: ${total:.2f}"
        )

        sale_id.delete(0, tk.END)
        sale_quantity.delete(0, tk.END)
        refresh_medicines()
        refresh_sales()

    except ValueError:
        messagebox.showerror("Error", "Enter valid ID and quantity!")


tk.Button(sale_frame, text="Complete Sale",
          bg=BLUE, fg=WHITE,
          command=sell_medicine,
          padx=25, pady=8).grid(
    row=2, column=0, columnspan=2, pady=15
)


# SALES HISTORY
sales_table = ttk.Treeview(
    sales_tab,
    columns=("ID", "Medicine", "Quantity",
             "Price", "Total", "Date"),
    show="headings"
)

for col in ("ID", "Medicine", "Quantity",
            "Price", "Total", "Date"):
    sales_table.heading(col, text=col)
    sales_table.column(col, width=130)

sales_table.pack(fill="both", expand=True,
                 padx=15, pady=15)


def refresh_sales():
    for item in sales_table.get_children():
        sales_table.delete(item)

    cur.execute("SELECT * FROM sales ORDER BY id DESC")

    for row in cur.fetchall():
        sales_table.insert(
            "", "end",
            values=(row[0], row[2], row[3],
                    row[4], row[5], row[6])
        )


# EXPIRY TAB
tk.Label(expiry_tab, text="Medicine Expiry Alerts",
         bg="#eef2f7", fg=NAVY,
         font=("Arial", 20, "bold")).pack(pady=20)

tk.Label(expiry_tab,
         text="Shows expired medicines and medicines expiring within 30 days.",
         bg="#eef2f7").pack(pady=5)

expiry_table = ttk.Treeview(
    expiry_tab,
    columns=("ID", "Medicine", "Stock", "Expiry", "Status"),
    show="headings"
)

for col in ("ID", "Medicine", "Stock", "Expiry", "Status"):
    expiry_table.heading(col, text=col)
    expiry_table.column(col, width=150)

expiry_table.pack(fill="both", expand=True, padx=20, pady=20)


# START APPLICATION
refresh_medicines()
refresh_sales()

root.mainloop()

db.close()
