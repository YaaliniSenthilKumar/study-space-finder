"""Little pictures drawn with simple shapes. Each one is drawn on a Canvas,
centered on (x, y)."""

import math
import random

WHITE = "white"
SOFT = "#ffffff"


def draw_bars(canvas, x, y):
    """A bar chart with a check mark: for 'Check availability'."""
    canvas.create_oval(x - 50, y - 50, x + 50, y + 50, fill="#5f7cf0", outline="")
    heights = [22, 36, 28]
    colors = ["#2e9e5b", "#f2a516", "#e04b4b"]
    for index, (height, color) in enumerate(zip(heights, colors)):
        left = x - 30 + index * 22
        canvas.create_rectangle(left, y + 28 - height, left + 16, y + 28, fill=color, outline="")
    canvas.create_line(x - 34, y + 30, x + 34, y + 30, fill=WHITE, width=3)


def draw_calendar(canvas, x, y):
    """A calendar page: for 'Book a room'."""
    canvas.create_oval(x - 50, y - 50, x + 50, y + 50, fill="#ffb347", outline="")
    canvas.create_rectangle(x - 30, y - 28, x + 30, y + 32, fill=WHITE, outline="")
    canvas.create_rectangle(x - 30, y - 28, x + 30, y - 10, fill="#d64545", outline="")
    canvas.create_oval(x - 20, y - 36, x - 12, y - 28, fill=WHITE, outline="")
    canvas.create_oval(x + 12, y - 36, x + 20, y - 28, fill=WHITE, outline="")
    for row in range(2):
        for column in range(3):
            left = x - 22 + column * 16
            top = y - 4 + row * 15
            canvas.create_rectangle(left, top, left + 10, top + 9, fill="#c9d1ff", outline="")
    canvas.create_line(x + 2, y + 21, x + 7, y + 26, x + 17, y + 12, fill="#2e9e5b", width=3)


def draw_cup(canvas, x, y):
    """A coffee cup with steam: for 'Order coffee or snacks'."""
    canvas.create_oval(x - 50, y - 50, x + 50, y + 50, fill="#c58b5a", outline="")
    for dx in (-12, 2, 16):
        canvas.create_line(
            x + dx, y - 14, x + dx - 5, y - 24, x + dx + 5, y - 34,
            smooth=True, fill=WHITE, width=3,
        )
    canvas.create_rectangle(x - 26, y - 8, x + 18, y + 26, fill=WHITE, outline="")
    canvas.create_arc(x + 8, y - 2, x + 38, y + 20, start=-90, extent=180,
                      style="arc", outline=WHITE, width=5)
    canvas.create_oval(x - 36, y + 24, x + 28, y + 36, fill="#8a5a3b", outline="")
    canvas.create_rectangle(x - 26, y - 8, x + 18, y + 2, fill="#8a5a3b", outline="")


def draw_sparkles(canvas, points, color):
    """Small plus-shaped sparkles. points is a list of (x, y, size)."""
    for x, y, size in points:
        canvas.create_line(x - size, y, x + size, y, fill=color, width=2)
        canvas.create_line(x, y - size, x, y + size, fill=color, width=2)


def draw_star(canvas, x, y, color="#f2a516", size=22):
    """A five-point star."""
    points = []
    for i in range(10):
        angle = math.radians(-90 + i * 36)
        radius = size if i % 2 == 0 else size * 0.45
        points += [x + radius * math.cos(angle), y + radius * math.sin(angle)]
    canvas.create_polygon(points, fill=color, outline="")


def draw_books(canvas, x, y, color="#5f7cf0"):
    """A little stack of three books."""
    shades = [color, "#f08c00", "#2e9e5b"]
    for i, shade in enumerate(shades):
        top = y + 18 - i * 14
        left = x - 26 + (i % 2) * 6
        canvas.create_rectangle(left, top, left + 52, top + 12, fill=shade, outline="")
        canvas.create_rectangle(left + 6, top + 4, left + 46, top + 8, fill="white", outline="")


def draw_pencil(canvas, x, y, color="#f2a516"):
    """A pencil lying on a slant."""
    canvas.create_polygon(
        x - 26, y + 14, x + 18, y - 30, x + 28, y - 20, x - 16, y + 24,
        fill=color, outline="",
    )
    canvas.create_polygon(x - 26, y + 14, x - 16, y + 24, x - 32, y + 32, fill="#f3d9b1", outline="")
    canvas.create_polygon(x - 30, y + 28, x - 32, y + 32, x - 27, y + 30, fill="#333333", outline="")
    canvas.create_polygon(x + 18, y - 30, x + 28, y - 20, x + 34, y - 26, x + 24, y - 36,
                          fill="#e88aa0", outline="")


def draw_cap(canvas, x, y, color="#1f2a68"):
    """A graduation cap."""
    canvas.create_polygon(x - 32, y - 4, x, y - 20, x + 32, y - 4, x, y + 12,
                          fill=color, outline="")
    canvas.create_polygon(x - 16, y + 4, x - 16, y + 18, x, y + 26, x + 16, y + 18, x + 16, y + 4,
                          x, y + 12, fill="#35439a", outline="")
    canvas.create_line(x + 26, y - 2, x + 26, y + 18, fill="#f2a516", width=3)
    canvas.create_oval(x + 22, y + 16, x + 30, y + 24, fill="#f2a516", outline="")


def draw_bulb(canvas, x, y, color="#ffd93d"):
    """A light bulb (an idea!)."""
    canvas.create_oval(x - 18, y - 28, x + 18, y + 8, fill=color, outline="")
    canvas.create_rectangle(x - 8, y + 6, x + 8, y + 22, fill="#9aa0ad", outline="")
    canvas.create_line(x - 8, y + 12, x + 8, y + 12, fill="white", width=2)
    for dx, dy in ((-30, -12), (30, -12), (0, -40)):
        canvas.create_line(x + dx * 0.7, y + dy * 0.8, x + dx, y + dy, fill=color, width=3)


def draw_laptop(canvas, x, y, color="#35439a"):
    """A laptop."""
    canvas.create_rectangle(x - 26, y - 22, x + 26, y + 10, fill=color, outline="")
    canvas.create_rectangle(x - 21, y - 17, x + 21, y + 5, fill="#c9d1ff", outline="")
    canvas.create_polygon(x - 34, y + 22, x - 26, y + 10, x + 26, y + 10, x + 34, y + 22,
                          fill="#9aa0ad", outline="")


def draw_mug(canvas, x, y, color="#e04b4b"):
    """A small mug."""
    canvas.create_rectangle(x - 18, y - 14, x + 14, y + 18, fill=color, outline="")
    canvas.create_arc(x + 6, y - 8, x + 28, y + 12, start=-90, extent=180,
                      style="arc", outline=color, width=5)
    canvas.create_line(x - 6, y - 22, x - 10, y - 30, x - 2, y - 38, smooth=True,
                       fill="#9aa0ad", width=2)


def draw_dots(canvas, width, height, colors, count=70):
    """Scatter small colored circles over the whole canvas (like confetti)."""
    rng = random.Random(7)       # the same seed gives the same pattern every time
    for _ in range(count):
        x = rng.uniform(0, width)
        y = rng.uniform(0, height)
        size = rng.choice([3, 4, 5, 7])
        canvas.create_oval(x - size, y - size, x + size, y + size,
                           fill=rng.choice(colors), outline="")
