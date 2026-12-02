
import tkinter as tk
import random
import math

# ==========================================
# WINDOW SETTINGS
# ==========================================

WIDTH = 1000
HEIGHT = 650

PARTICLE_COUNT = 400

BG = "#03040A"

root = tk.Tk()
root.title("NEON PARTICLE UNIVERSE")
root.geometry("1020x720")
root.configure(bg=BG)
root.resizable(False, False)


# ==========================================
# NEON COLOR PALETTE
# ==========================================

COLORS = [
    "#00F5FF",  # Electric cyan
    "#008CFF",  # Electric blue
    "#8A2BFF",  # Purple
    "#FF00AA",  # Hot pink
    "#FF5C00",  # Neon orange
    "#00FF9D",  # Neon green
    "#FFE600"   # Neon yellow
]


# ==========================================
# CANVAS
# ==========================================

canvas = tk.Canvas(
    root,
    width=WIDTH,
    height=HEIGHT,
    bg=BG,
    highlightthickness=0
)

canvas.pack(padx=10, pady=5)


# ==========================================
# COLOR FUNCTIONS
# ==========================================

def hex_to_rgb(color):

    color = color.lstrip("#")

    return tuple(
        int(color[i:i+2], 16)
        for i in (0, 2, 4)
    )


def rgb_to_hex(rgb):

    return "#{:02x}{:02x}{:02x}".format(
        *[
            max(0, min(255, int(value)))
            for value in rgb
        ]
    )


def blend(color1, color2, amount):

    c1 = hex_to_rgb(color1)
    c2 = hex_to_rgb(color2)

    result = [
        c1[i] + (c2[i] - c1[i]) * amount
        for i in range(3)
    ]

    return rgb_to_hex(result)


# ==========================================
# MOUSE SETTINGS
# ==========================================

mouse_x = -1000
mouse_y = -1000

mouse_active = False

selected = None

last_mouse_x = 0
last_mouse_y = 0

REPULSION_RADIUS = 135
REPULSION_FORCE = 0.65


# ==========================================
# PARTICLE CLASS
# ==========================================

class Particle:

    def __init__(self):

        self.radius = random.choices(
            [3, 4, 5, 7, 9, 12],
            weights=[15, 25, 25, 20, 12, 3]
        )[0]

        self.x = random.uniform(
            self.radius,
            WIDTH - self.radius
        )

        self.y = random.uniform(
            self.radius,
            HEIGHT - self.radius
        )

        self.vx = random.uniform(-2.5, 2.5)
        self.vy = random.uniform(-2.5, 2.5)

        self.color = random.choice(COLORS)

        self.flash = 0

    # --------------------------------------

    def move(self):

        self.x += self.vx
        self.y += self.vy

        # Left and right walls

        if self.x - self.radius <= 0:

            self.x = self.radius
            self.vx = abs(self.vx)
            self.flash = 1

        elif self.x + self.radius >= WIDTH:

            self.x = WIDTH - self.radius
            self.vx = -abs(self.vx)
            self.flash = 1

        # Top and bottom walls

        if self.y - self.radius <= 0:

            self.y = self.radius
            self.vy = abs(self.vy)
            self.flash = 1

        elif self.y + self.radius >= HEIGHT:

            self.y = HEIGHT - self.radius
            self.vy = -abs(self.vy)
            self.flash = 1

        # Gradually reduce collision glow

        self.flash = max(
            0,
            self.flash - 0.035
        )

    # --------------------------------------

    def mouse_repel(self):

        if not mouse_active:
            return

        if self is selected:
            return

        dx = self.x - mouse_x
        dy = self.y - mouse_y

        distance = math.hypot(dx, dy)

        if 0 < distance < REPULSION_RADIUS:

            # Stronger force when cursor is closer

            strength = (
                1 - distance / REPULSION_RADIUS
            )

            force = REPULSION_FORCE * strength

            self.vx += (dx / distance) * force
            self.vy += (dy / distance) * force

            # Limit maximum speed

            self.vx = max(-9, min(9, self.vx))
            self.vy = max(-9, min(9, self.vy))

    # --------------------------------------

    def draw(self):

        r = self.radius

        # Brighten particle during collision

        main_color = blend(
            self.color,
            "#FFFFFF",
            self.flash * 0.75
        )

        # Outer glow

        glow_layers = [
            (3.2, 0.13),
            (2.5, 0.22),
            (1.9, 0.38),
            (1.4, 0.65)
        ]

        for size, brightness in glow_layers:

            glow_radius = r * size

            glow_color = blend(
                BG,
                main_color,
                brightness
            )

            canvas.create_oval(
                self.x - glow_radius,
                self.y - glow_radius,
                self.x + glow_radius,
                self.y + glow_radius,
                fill=glow_color,
                outline="",
                tags="dynamic"
            )

        # Main bright particle

        canvas.create_oval(
            self.x - r,
            self.y - r,
            self.x + r,
            self.y + r,
            fill=main_color,
            outline="",
            tags="dynamic"
        )

        # Small white highlight

        highlight = max(1, r * 0.28)

        canvas.create_oval(
            self.x - highlight,
            self.y - highlight,
            self.x + highlight,
            self.y + highlight,
            fill="#FFFFFF",
            outline="",
            tags="dynamic"
        )


# ==========================================
# CREATE 400 PARTICLES
# ==========================================

particles = []


def create_particles():

    global particles

    particles = []

    attempts = 0

    while len(particles) < PARTICLE_COUNT and attempts < 12000:

        new_particle = Particle()

        overlapping = False

        for p in particles:

            distance = math.hypot(
                new_particle.x - p.x,
                new_particle.y - p.y
            )

            if distance < (
                new_particle.radius + p.radius + 2
            ):

                overlapping = True
                break

        if not overlapping:
            particles.append(new_particle)

        attempts += 1


create_particles()


# ==========================================
# PARTICLE COLLISION SYSTEM
# ==========================================

def check_collisions():

    # Spatial grid improves performance

    cell_size = 40

    grid = {}

    for index, p in enumerate(particles):

        cell_x = int(p.x // cell_size)
        cell_y = int(p.y // cell_size)

        key = (cell_x, cell_y)

        if key not in grid:
            grid[key] = []

        grid[key].append(index)

    # Check nearby cells

    for i, p1 in enumerate(particles):

        cell_x = int(p1.x // cell_size)
        cell_y = int(p1.y // cell_size)

        for offset_x in (-1, 0, 1):

            for offset_y in (-1, 0, 1):

                key = (
                    cell_x + offset_x,
                    cell_y + offset_y
                )

                for j in grid.get(key, []):

                    if j <= i:
                        continue

                    p2 = particles[j]

                    if p1 is selected or p2 is selected:
                        continue

                    dx = p2.x - p1.x
                    dy = p2.y - p1.y

                    distance = math.hypot(dx, dy)

                    minimum = p1.radius + p2.radius

                    if distance < minimum:

                        if distance == 0:

                            dx = 0.01
                            distance = 0.01

                        # Collision normal

                        nx = dx / distance
                        ny = dy / distance

                        # Separate particles

                        overlap = minimum - distance

                        p1.x -= nx * overlap / 2
                        p1.y -= ny * overlap / 2

                        p2.x += nx * overlap / 2
                        p2.y += ny * overlap / 2

                        # Relative velocity

                        rvx = p2.vx - p1.vx
                        rvy = p2.vy - p1.vy

                        velocity = rvx * nx + rvy * ny

                        # Elastic collision

                        if velocity < 0:

                            restitution = 0.92

                            impulse = (
                                -(1 + restitution) *
                                velocity / 2
                            )

                            p1.vx -= impulse * nx
                            p1.vy -= impulse * ny

                            p2.vx += impulse * nx
                            p2.vy += impulse * ny

                            # Collision glow

                            p1.flash = 1
                            p2.flash = 1


# ==========================================
# MOUSE MOVEMENT
# ==========================================

def mouse_move(event):

    global mouse_x, mouse_y, mouse_active

    mouse_x = event.x
    mouse_y = event.y

    mouse_active = True


def mouse_leave(event):

    global mouse_active

    mouse_active = False


def mouse_down(event):

    global selected
    global last_mouse_x, last_mouse_y

    closest = None
    closest_distance = 35

    for p in particles:

        distance = math.hypot(
            event.x - p.x,
            event.y - p.y
        )

        if distance < p.radius + 15:

            if distance < closest_distance:

                closest = p
                closest_distance = distance

    selected = closest

    last_mouse_x = event.x
    last_mouse_y = event.y


def mouse_drag(event):

    global last_mouse_x, last_mouse_y

    if selected is not None:

        dx = event.x - last_mouse_x
        dy = event.y - last_mouse_y

        selected.x = max(
            selected.radius,
            min(WIDTH - selected.radius, event.x)
        )

        selected.y = max(
            selected.radius,
            min(HEIGHT - selected.radius, event.y)
        )

        selected.vx = max(-10, min(10, dx * 0.3))
        selected.vy = max(-10, min(10, dy * 0.3))

        last_mouse_x = event.x
        last_mouse_y = event.y


def mouse_up(event):

    global selected

    selected = None


canvas.bind("<Motion>", mouse_move)
canvas.bind("<Leave>", mouse_leave)

canvas.bind("<ButtonPress-1>", mouse_down)
canvas.bind("<B1-Motion>", mouse_drag)
canvas.bind("<ButtonRelease-1>", mouse_up)


# ==========================================
# SIMULATION CONTROLS
# ==========================================

running = True


def toggle_simulation():

    global running

    running = not running

    if running:
        pause_button.config(text="PAUSE")
    else:
        pause_button.config(text="RESUME")


def reset_simulation():

    create_particles()
    canvas.delete("dynamic")


# ==========================================
# ANIMATION LOOP
# ==========================================

def animate():

    canvas.delete("dynamic")

    if running:

        # Repel particles from cursor

        for p in particles:
            p.mouse_repel()

        # Move particles

        for p in particles:

            if p is not selected:
                p.move()

        # Check collisions

        check_collisions()

        # Draw particles

        for p in particles:
            p.draw()

        # Update counter

        counter.config(
            text=f"PARTICLES: {len(particles)}"
        )

    root.after(16, animate)


# ==========================================
# CONTROL PANEL
# ==========================================

panel = tk.Frame(
    root,
    bg=BG
)

panel.pack(fill="x", padx=20, pady=8)


pause_button = tk.Button(
    panel,
    text="PAUSE",
    command=toggle_simulation,
    bg="#101A32",
    fg="#00F5FF",
    activebackground="#203B62",
    activeforeground="white",
    relief="flat",
    font=("Arial", 11, "bold"),
    padx=25,
    pady=9,
    cursor="hand2"
)

pause_button.pack(side="left", padx=8)


reset_button = tk.Button(
    panel,
    text="RESET",
    command=reset_simulation,
    bg="#101A32",
    fg="#FF4FA3",
    activebackground="#482044",
    activeforeground="white",
    relief="flat",
    font=("Arial", 11, "bold"),
    padx=25,
    pady=9,
    cursor="hand2"
)

reset_button.pack(side="left", padx=8)


counter = tk.Label(
    panel,
    text=f"PARTICLES: {PARTICLE_COUNT}",
    bg=BG,
    fg="#00F5FF",
    font=("Arial", 11, "bold")
)

counter.pack(side="right", padx=15)


# ==========================================
# START
# ==========================================

animate()

root.mainloop()
