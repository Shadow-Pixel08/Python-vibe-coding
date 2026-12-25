
import tkinter as tk
import random
import math

# ==========================================
#           NEON SPACE SURVIVOR
# ==========================================

WIDTH = 900
HEIGHT = 650

root = tk.Tk()
root.title("NEON SPACE SURVIVOR")
root.resizable(False, False)

canvas = tk.Canvas(
    root,
    width=WIDTH,
    height=HEIGHT,
    bg="#05051a",
    highlightthickness=0
)
canvas.pack()

NEON = [
    "#00ffff",
    "#ff00ff",
    "#39ff14",
    "#ffff00",
    "#ff3366",
    "#ff8800"
]

keys = set()
stars = []
enemies = []
bullets = []
particles = []
powerups = []

high_score = 0
state = "menu"
mouse_fire = False

px = WIDTH / 2
py = HEIGHT - 100
health = 100
score = 0
level = 1
frame = 0
cooldown = 0
rapid_fire = 0
shield = 0

# ==========================================
#               BACKGROUND
# ==========================================

for i in range(150):
    stars.append([
        random.randint(0, WIDTH),
        random.randint(0, HEIGHT),
        random.uniform(0.5, 4),
        random.choice(["#ffffff", "#555599",
                       "#00aaff", "#aa55ff"])
    ])


def draw_background():
    for x in range(0, WIDTH, 60):
        canvas.create_line(
            x, 0, x, HEIGHT, fill="#10102b"
        )

    for y in range(0, HEIGHT, 60):
        canvas.create_line(
            0, y, WIDTH, y, fill="#10102b"
        )

    for star in stars:
        star[1] += star[2]

        if star[1] > HEIGHT:
            star[1] = 0
            star[0] = random.randint(0, WIDTH)

        x, y, speed, colour = star
        size = speed / 2

        canvas.create_oval(
            x, y, x + size, y + size,
            fill=colour, outline=""
        )


# ==========================================
#               PARTICLES
# ==========================================

def explosion(x, y, colour, amount=25):
    for i in range(amount):
        angle = random.uniform(0, math.pi * 2)
        speed = random.uniform(1, 7)

        particles.append([
            x, y,
            math.cos(angle) * speed,
            math.sin(angle) * speed,
            random.randint(12, 35),
            colour
        ])


def update_particles():
    for p in particles[:]:
        p[0] += p[2]
        p[1] += p[3]
        p[4] -= 1

        if p[4] <= 0:
            particles.remove(p)
            continue

        size = max(1, p[4] / 8)

        canvas.create_oval(
            p[0] - size, p[1] - size,
            p[0] + size, p[1] + size,
            fill=p[5], outline=""
        )


# ==========================================
#                 PLAYER
# ==========================================

def draw_player():
    # Animated rocket flame
    flame = random.randint(15, 35)

    canvas.create_polygon(
        px - 10, py + 15,
        px, py + 15 + flame,
        px + 10, py + 15,
        fill="#ff6600", outline="#ffff00"
    )

    # Spaceship wings
    canvas.create_polygon(
        px, py - 30,
        px - 27, py + 22,
        px, py + 10,
        px + 27, py + 22,
        fill="#073b66",
        outline="#00ffff",
        width=3
    )

    # Cockpit
    canvas.create_oval(
        px - 7, py - 12,
        px + 7, py + 8,
        fill="#ffffff",
        outline="#00ffff",
        width=2
    )

    # Shield
    if shield > 0:
        canvas.create_oval(
            px - 38, py - 38,
            px + 38, py + 38,
            outline="#39ff14", width=3
        )


def move_player():
    global px, py

    speed = 7

    if "left" in keys or "a" in keys:
        px -= speed
    if "right" in keys or "d" in keys:
        px += speed
    if "up" in keys or "w" in keys:
        py -= speed
    if "down" in keys or "s" in keys:
        py += speed

    px = max(30, min(WIDTH - 30, px))
    py = max(80, min(HEIGHT - 40, py))


# ==========================================
#                 BULLETS
# ==========================================

def shoot():
    global cooldown

    if cooldown > 0:
        return

    bullets.append([px, py - 30, 0])

    if rapid_fire > 0:
        bullets.append([px - 15, py - 10, -2])
        bullets.append([px + 15, py - 10, 2])
        cooldown = 5
    else:
        cooldown = 12


def update_bullets():
    for b in bullets[:]:
        b[0] += b[2]
        b[1] -= 13

        if b[1] < -20 or not 0 <= b[0] <= WIDTH:
            bullets.remove(b)
            continue

        canvas.create_line(
            b[0], b[1],
            b[0], b[1] + 20,
            fill="#005566", width=9
        )

        canvas.create_line(
            b[0], b[1],
            b[0], b[1] + 20,
            fill="#00ffff", width=4
        )


# ==========================================
#                 ENEMIES
# ==========================================

def spawn_enemy():
    size = random.randint(15, 28)

    enemies.append({
        "x": random.randint(40, WIDTH - 40),
        "y": -40,
        "size": size,
        "speed": random.uniform(1.5, 3.5)
                 + level * 0.3,
        "colour": random.choice(NEON),
        "phase": random.uniform(0, 6.28),
        "hp": 2 if level >= 4 else 1
    })


def update_enemies():
    global health, score

    for e in enemies[:]:
        e["y"] += e["speed"]
        e["phase"] += 0.06
        e["x"] += math.sin(e["phase"]) * 1.8

        x = e["x"]
        y = e["y"]
        s = e["size"]
        colour = e["colour"]

        # Enemy spaceship
        canvas.create_polygon(
            x - s, y - s,
            x + s, y - s,
            x + s / 2, y + s,
            x, y + s / 2,
            x - s / 2, y + s,
            fill="#20102f",
            outline=colour,
            width=3
        )

        canvas.create_oval(
            x - 7, y - 7,
            x + 7, y + 7,
            fill=colour, outline="white"
        )

        # Bullet collision
        destroyed = False

        for b in bullets[:]:
            distance = math.hypot(
                b[0] - x, b[1] - y
            )

            if distance < s + 5:
                bullets.remove(b)
                e["hp"] -= 1

                explosion(x, y, colour, 6)

                if e["hp"] <= 0:
                    enemies.remove(e)
                    explosion(x, y, colour, 30)
                    score += 100
                    destroyed = True

                    if random.random() < 0.22:
                        spawn_powerup(x, y)

                    break

        if destroyed:
            continue

        # Player collision
        if math.hypot(px - x, py - y) < s + 20:
            enemies.remove(e)
            explosion(x, y, colour, 35)

            if shield <= 0:
                health -= 20
                explosion(px, py, "#ff3366", 20)

            continue

        # Enemy escapes
        if y > HEIGHT + 40:
            enemies.remove(e)
            health -= 5


# ==========================================
#                POWER-UPS
# ==========================================

def spawn_powerup(x, y):
    kind = random.choice(["H", "R", "S"])

    colours = {
        "H": "#ff3366",
        "R": "#ffff00",
        "S": "#39ff14"
    }

    powerups.append([x, y, kind, colours[kind]])


def update_powerups():
    global health, rapid_fire, shield, score

    for p in powerups[:]:
        p[1] += 2

        x, y, kind, colour = p

        canvas.create_oval(
            x - 15, y - 15,
            x + 15, y + 15,
            fill="#15152b",
            outline=colour, width=3
        )

        canvas.create_text(
            x, y, text=kind,
            fill=colour,
            font=("Arial", 15, "bold")
        )

        if math.hypot(px - x, py - y) < 35:

            if kind == "H":
                health = min(100, health + 30)

            elif kind == "R":
                rapid_fire = 600

            elif kind == "S":
                shield = 500

            score += 50
            explosion(x, y, colour, 20)
            powerups.remove(p)

        elif y > HEIGHT + 20:
            powerups.remove(p)


# ==========================================
#              HEADS-UP DISPLAY
# ==========================================

def draw_hud():
    canvas.create_rectangle(
        0, 0, WIDTH, 60,
        fill="#09091f", outline="#222255"
    )

    canvas.create_text(
        20, 20,
        text=f"SCORE: {score:06}",
        anchor="w",
        fill="#00ffff",
        font=("Consolas", 18, "bold")
    )

    canvas.create_text(
        WIDTH / 2, 20,
        text=f"LEVEL {level}",
        fill="#ffff00",
        font=("Consolas", 18, "bold")
    )

    canvas.create_text(
        WIDTH - 20, 20,
        text=f"BEST: {high_score}",
        anchor="e",
        fill="#ff00ff",
        font=("Consolas", 16, "bold")
    )

    canvas.create_text(
        20, 44,
        text="HP",
        fill="white",
        anchor="w",
        font=("Arial", 11, "bold")
    )

    canvas.create_rectangle(
        50, 37, 250, 51,
        fill="#331122",
        outline="#ffffff"
    )

    colour = "#39ff14"

    if health <= 50:
        colour = "#ffff00"

    if health <= 25:
        colour = "#ff3366"

    canvas.create_rectangle(
        50, 37,
        50 + max(0, health) * 2, 51,
        fill=colour, outline=""
    )

    effects = []

    if rapid_fire > 0:
        effects.append(
            f"RAPID FIRE {rapid_fire / 60:.1f}s"
        )

    if shield > 0:
        effects.append(
            f"SHIELD {shield / 60:.1f}s"
        )

    canvas.create_text(
        WIDTH - 20, 44,
        text="   ".join(effects),
        fill="#39ff14",
        anchor="e",
        font=("Consolas", 11, "bold")
    )


# ==========================================
#               GAME SCREENS
# ==========================================

def draw_menu():
    canvas.create_text(
        WIDTH / 2, 140,
        text="NEON",
        fill="#00ffff",
        font=("Arial", 76, "bold")
    )

    canvas.create_text(
        WIDTH / 2, 220,
        text="SPACE SURVIVOR",
        fill="#ff00ff",
        font=("Arial", 38, "bold")
    )

    canvas.create_text(
        WIDTH / 2, 300,
        text="DESTROY. COLLECT. SURVIVE.",
        fill="#ffff00",
        font=("Consolas", 19, "bold")
    )

    canvas.create_text(
        WIDTH / 2, 370,
        text="WASD / Arrow Keys  -  Move\n"
             "SPACE / Mouse Click  -  Shoot\n"
             "P  -  Pause     R  -  Restart",
        fill="white",
        font=("Consolas", 15),
        justify="center"
    )

    canvas.create_rectangle(
        280, 445, 620, 510,
        fill="#073b66",
        outline="#00ffff",
        width=3
    )

    canvas.create_text(
        WIDTH / 2, 477,
        text="START GAME",
        fill="#00ffff",
        font=("Arial", 25, "bold")
    )

    canvas.create_text(
        WIDTH / 2, 550,
        text="Press ENTER or click START",
        fill="#aaaaee",
        font=("Consolas", 14)
    )

    canvas.create_text(
        WIDTH / 2, 600,
        text="H = Health    R = Rapid Fire    S = Shield",
        fill="#39ff14",
        font=("Consolas", 13)
    )


def draw_game_over():
    canvas.create_rectangle(
        160, 120, 740, 540,
        fill="#09091f",
        outline="#ff3366",
        width=4
    )

    canvas.create_text(
        WIDTH / 2, 200,
        text="GAME OVER",
        fill="#ff3366",
        font=("Arial", 48, "bold")
    )

    canvas.create_text(
        WIDTH / 2, 290,
        text=f"FINAL SCORE: {score}",
        fill="#00ffff",
        font=("Consolas", 25, "bold")
    )

    canvas.create_text(
        WIDTH / 2, 340,
        text=f"LEVEL REACHED: {level}",
        fill="#ffff00",
        font=("Consolas", 20)
    )

    canvas.create_text(
        WIDTH / 2, 390,
        text=f"HIGH SCORE: {high_score}",
        fill="#ff00ff",
        font=("Consolas", 20)
    )

    canvas.create_rectangle(
        280, 440, 620, 500,
        fill="#073b66",
        outline="#00ffff",
        width=3
    )

    canvas.create_text(
        WIDTH / 2, 470,
        text="PLAY AGAIN",
        fill="#00ffff",
        font=("Arial", 23, "bold")
    )


def draw_pause():
    canvas.create_rectangle(
        220, 220, 680, 430,
        fill="#09091f",
        outline="#ffff00",
        width=3
    )

    canvas.create_text(
        WIDTH / 2, 290,
        text="PAUSED",
        fill="#ffff00",
        font=("Arial", 48, "bold")
    )

    canvas.create_text(
        WIDTH / 2, 370,
        text="Press P to resume",
        fill="white",
        font=("Consolas", 18)
    )


# ==========================================
#                RESET GAME
# ==========================================

def start_game():
    global px, py, health, score, level
    global frame, cooldown, rapid_fire, shield
    global state, mouse_fire

    px = WIDTH / 2
    py = HEIGHT - 100

    health = 100
    score = 0
    level = 1
    frame = 0
    cooldown = 0
    rapid_fire = 0
    shield = 0
    mouse_fire = False

    enemies.clear()
    bullets.clear()
    particles.clear()
    powerups.clear()
    keys.clear()

    state = "playing"


# ==========================================
#                  CONTROLS
# ==========================================

def key_down(event):
    global state

    key = event.keysym.lower()
    already_pressed = key in keys
    keys.add(key)

    if key == "escape":
        root.destroy()
        return

    if already_pressed:
        return

    if key == "return" and state in (
        "menu", "gameover"
    ):
        start_game()

    elif key == "r":
        start_game()

    elif key == "p":
        if state == "playing":
            state = "paused"

        elif state == "paused":
            state = "playing"


def key_up(event):
    keys.discard(event.keysym.lower())


def mouse_down(event):
    global mouse_fire

    if state == "menu":
        if 280 <= event.x <= 620 and 445 <= event.y <= 510:
            start_game()

    elif state == "gameover":
        if 280 <= event.x <= 620 and 440 <= event.y <= 500:
            start_game()

    elif state == "playing":
        mouse_fire = True


def mouse_up(event):
    global mouse_fire
    mouse_fire = False


def clear_controls(event):
    global mouse_fire
    keys.clear()
    mouse_fire = False


root.bind("<KeyPress>", key_down)
root.bind("<KeyRelease>", key_up)
root.bind("<ButtonPress-1>", mouse_down)
root.bind("<ButtonRelease-1>", mouse_up)
root.bind("<FocusOut>", clear_controls)


# ==========================================
#                 GAME LOOP
# ==========================================

def game_loop():
    global frame, level, cooldown
    global rapid_fire, shield
    global state, high_score

    canvas.delete("all")
    draw_background()

    if state == "menu":
        draw_menu()

    elif state == "playing":
        frame += 1
        level = 1 + score // 1000

        cooldown = max(0, cooldown - 1)
        rapid_fire = max(0, rapid_fire - 1)
        shield = max(0, shield - 1)

        move_player()

        if "space" in keys or mouse_fire:
            shoot()

        spawn_rate = max(12, 65 - level * 5)

        if frame % spawn_rate == 0:
            spawn_enemy()

        update_bullets()
        update_enemies()
        update_powerups()
        update_particles()

        draw_player()

        high_score = max(high_score, score)

        draw_hud()

        if health <= 0:
            state = "gameover"

    elif state == "paused":
        draw_player()
        draw_hud()
        draw_pause()

    elif state == "gameover":
        update_particles()
        draw_game_over()

    root.after(16, game_loop)


# ==========================================
#                 START
# ==========================================

game_loop()
root.mainloop()
