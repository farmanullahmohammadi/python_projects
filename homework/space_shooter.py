
import tkinter as tk
import random
import math

# Game Settings
WIDTH = 800
HEIGHT = 600

root = tk.Tk()
root.title("Space Shooter Game")
root.resizable(False, False)

canvas = tk.Canvas(
    root,
    width=WIDTH,
    height=HEIGHT,
    bg="#05051f",
    highlightthickness=0
)
canvas.pack()

# Game Variables
score = 0
lives = 3
game_over = False
bullets = []
enemies = []
stars = []
keys = set()

# Background Stars
for i in range(80):
    x = random.randint(0, WIDTH)
    y = random.randint(0, HEIGHT)
    star = canvas.create_oval(
        x, y, x+2, y+2,
        fill="white",
        outline=""
    )
    stars.append(star)

# Player Ship
player_x = WIDTH // 2
player_y = HEIGHT - 80

player = canvas.create_polygon(
    player_x, player_y - 30,
    player_x - 25, player_y + 25,
    player_x, player_y + 15,
    player_x + 25, player_y + 25,
    fill="#00ccff",
    outline="white",
    width=2
)

# HUD
score_text = canvas.create_text(
    100, 30,
    text="Score: 0",
    fill="white",
    font=("Arial", 18, "bold")
)

lives_text = canvas.create_text(
    680, 30,
    text="Lives: 3",
    fill="white",
    font=("Arial", 18, "bold")
)

# Keyboard Controls
def key_down(event):
    keys.add(event.keysym.lower())

def key_up(event):
    keys.discard(event.keysym.lower())

root.bind("<KeyPress>", key_down)
root.bind("<KeyRelease>", key_up)

# Shoot Bullet
def shoot():
    x1, y1, x2, y2 = canvas.bbox(player)

    bullet = canvas.create_rectangle(
        (x1+x2)//2 - 3,
        y1 - 15,
        (x1+x2)//2 + 3,
        y1,
        fill="#00ffff",
        outline=""
    )

    bullets.append(bullet)

# Create Enemy
def create_enemy():
    if game_over:
        return

    x = random.randint(30, WIDTH - 30)

    enemy = canvas.create_polygon(
        x, 0,
        x-25, 30,
        x-15, 40,
        x, 32,
        x+15, 40,
        x+25, 30,
        fill=random.choice(["red", "purple", "lime"]),
        outline="white"
    )

    enemies.append(enemy)

# Collision Detection
def collision(obj1, obj2):
    box1 = canvas.bbox(obj1)
    box2 = canvas.bbox(obj2)

    if not box1 or not box2:
        return False

    return (
        box1[0] < box2[2] and
        box1[2] > box2[0] and
        box1[1] < box2[3] and
        box1[3] > box2[1]
    )

# Game Over
def end_game():
    global game_over

    game_over = True

    canvas.create_rectangle(
        150, 200, 650, 400,
        fill="#111133",
        outline="#00ccff",
        width=3
    )

    canvas.create_text(
        400, 260,
        text="GAME OVER",
        fill="red",
        font=("Arial", 38, "bold")
    )

    canvas.create_text(
        400, 320,
        text=f"Final Score: {score}",
        fill="white",
        font=("Arial", 22, "bold")
    )

    canvas.create_text(
        400, 365,
        text="Press R to Restart",
        fill="#00ffff",
        font=("Arial", 16)
    )

# Restart Game
def restart(event=None):
    global score, lives, game_over
    global bullets, enemies, player_x

    if not game_over:
        return

    for obj in bullets + enemies:
        canvas.delete(obj)

    canvas.delete(player)

    # Remove Game Over Screen
    canvas.delete("all")

    bullets = []
    enemies = []
    stars.clear()

    score = 0
    lives = 3
    game_over = False
    player_x = WIDTH // 2

    start_game()

root.bind("r", restart)
root.bind("R", restart)

# Main Game Loop
def game_loop():
    global player_x, score, lives

    if game_over:
        return

    # Player Movement
    if "left" in keys and player_x > 30:
        player_x -= 7

    if "right" in keys and player_x < WIDTH - 30:
        player_x += 7

    if "up" in keys and player_y > 40:
        pass

    if "space" in keys:
        if game_loop.shoot_timer <= 0:
            shoot()
            game_loop.shoot_timer = 12

    if game_loop.shoot_timer > 0:
        game_loop.shoot_timer -= 1

    canvas.coords(
        player,
        player_x, player_y - 30,
        player_x - 25, player_y + 25,
        player_x, player_y + 15,
        player_x + 25, player_y + 25
    )

    # Move Bullets
    for bullet in bullets[:]:
        canvas.move(bullet, 0, -12)

        if canvas.coords(bullet)[1] < 0:
            canvas.delete(bullet)
            bullets.remove(bullet)

    # Move Enemies
    for enemy in enemies[:]:
        speed = 2 + score // 100
        canvas.move(enemy, 0, speed)

        if canvas.bbox(enemy)[3] > HEIGHT:
            canvas.delete(enemy)
            enemies.remove(enemy)

            lives -= 1
            canvas.itemconfig(
                lives_text,
                text=f"Lives: {lives}"
            )

            if lives <= 0:
                end_game()
                return

    # Bullet and Enemy Collision
    for bullet in bullets[:]:
        for enemy in enemies[:]:

            if collision(bullet, enemy):
                canvas.delete(bullet)
                canvas.delete(enemy)

                bullets.remove(bullet)
                enemies.remove(enemy)

                score += 10

                canvas.itemconfig(
                    score_text,
                    text=f"Score: {score}"
                )

                break

    # Move Background Stars
    for star in stars:
        canvas.move(star, 0, 2)

        if canvas.coords(star)[1] > HEIGHT:
            x = random.randint(0, WIDTH)
            canvas.coords(star, x, 0, x+2, 2)

    root.after(20, game_loop)

game_loop.shoot_timer = 0

# Enemy Spawning
def spawn_enemies():
    if not game_over:
        create_enemy()

        delay = max(300, 1000 - score // 10)
        root.after(delay, spawn_enemies)

# Start Game
def start_game():
    global player

    player = canvas.create_polygon(
        player_x, player_y - 30,
        player_x - 25, player_y + 25,
        player_x, player_y + 15,
        player_x + 25, player_y + 25,
        fill="#00ccff",
        outline="white",
        width=2
    )

    # HUD
    global score_text, lives_text

    score_text = canvas.create_text(
        100, 30,
        text=f"Score: {score}",
        fill="white",
        font=("Arial", 18, "bold")
    )

    lives_text = canvas.create_text(
        680, 30,
        text=f"Lives: {lives}",
        fill="white",
        font=("Arial", 18, "bold")
    )

    game_loop.shoot_timer = 0

    game_loop()
    spawn_enemies()

start_game()

root.mainloop()
