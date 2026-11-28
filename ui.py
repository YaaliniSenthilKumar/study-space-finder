"""Shared colors and small building blocks used by every window."""
import tkinter as tk
from tkinter import ttk

# Colors. Setting every color ourselves keeps the window looking the same
# whether the Mac is in light mode or dark mode.
BG = "#f3f5fb"
HEADER_BG = "#1f2a68"
HEADER_TEXT = "#ffffff"
HEADER_SUBTEXT = "#c9d1ff"
BACK_BG = "#35439a"
CARD_BG = "#ffffff"
CARD_BORDER = "#dfe3ee"
BEST_BG = "#fff6d6"
BEST_BORDER = "#f5a623"
SUCCESS_BG = "#e6f6ec"
SUCCESS_BORDER = "#2e9e5b"
TEXT = "#1f2430"
MUTED = "#6b7280"
ERROR = "#c62828"
BAR_BG = "#e5e7eb"
BLUE = "#3b5bdb"
BLUE_HOVER = "#2f4ac0"
ORANGE = "#f08c00"
ORANGE_HOVER = "#d97d00"
RED = "#d64545"
RED_HOVER = "#b83a3a"
STATUS_COLORS = {"Quiet": "#2e9e5b", "Filling up": "#f2a516", "Full": "#e04b4b"}


def make_button(parent, text, color, hover_color, command, side="left"):
    """A colored button. (Plain Mac buttons ignore colors, so we use a Label.)"""
    button = tk.Label(
        parent,
        text=text,
        bg=color,
        fg="white",
        font=("Helvetica", 13, "bold"),
        padx=16,
        pady=7,
        cursor="hand2",
    )
    button.pack(side=side, padx=5)
    button.bind("<Button-1>", lambda event: command())
    button.bind("<Enter>", lambda event: button.config(bg=hover_color))
    button.bind("<Leave>", lambda event: button.config(bg=color))
    return button


def make_picker(parent, label, values, width, start_value, on_change):
    """A label and a dropdown. Calls on_change() whenever a new choice is picked."""
    tk.Label(
        parent, text=label, bg=BG, fg=TEXT, font=("Helvetica", 13, "bold")
    ).pack(side="left", padx=(0, 4))
    box = ttk.Combobox(parent, values=values, state="readonly", width=width)
    box.set(start_value)
    box.pack(side="left", padx=(0, 14))
    box.bind("<<ComboboxSelected>>", lambda event: on_change())
    return box


def build_header(parent, title, subtitle, back_command=None):
    """The navy bar at the top. Optionally has a Home button on the right."""
    header = tk.Frame(parent, bg=HEADER_BG)
    header.pack(fill="x")

    words = tk.Frame(header, bg=HEADER_BG)
    words.pack(side="left", padx=20, pady=14)
    tk.Label(
        words, text=title, bg=HEADER_BG, fg=HEADER_TEXT, font=("Helvetica", 24, "bold")
    ).pack(anchor="w")
    tk.Label(
        words, text=subtitle, bg=HEADER_BG, fg=HEADER_SUBTEXT, font=("Helvetica", 13)
    ).pack(anchor="w")

    if back_command is not None:
        back = tk.Label(
            header,
            text="< Home",
            bg=BACK_BG,
            fg="white",
            font=("Helvetica", 12, "bold"),
            padx=14,
            pady=6,
            cursor="hand2",
        )
        back.pack(side="right", padx=20)
        back.bind("<Button-1>", lambda event: back_command())
    return header


CARD_WIDTH = 220
CARD_HEIGHT = 300
CARD_CORNER = 28      # how round the corners are


def rounded_rectangle(canvas, x1, y1, x2, y2, radius, **options):
    """Draw a rectangle with round corners (a smoothed polygon)."""
    points = [
        x1 + radius, y1, x2 - radius, y1, x2, y1, x2, y1 + radius,
        x2, y2 - radius, x2, y2, x2 - radius, y2, x1 + radius, y2,
        x1, y2, x1, y2 - radius, x1, y1 + radius, x1, y1,
    ]
    return canvas.create_polygon(points, smooth=True, **options)


def make_option_card(parent, title, description, color, hover_color, command, draw_sticker):
    """A big clickable card with round corners, used on the home screen.

    Every card is drawn on a Canvas with the same fixed size, so they always
    match. draw_sticker(canvas, x, y) draws the little picture at the top.
    """
    card = tk.Canvas(
        parent,
        width=CARD_WIDTH,
        height=CARD_HEIGHT,
        bg=parent.cget("bg"),       # the corners show the background behind the card
        highlightthickness=0,
        cursor="hand2",
    )
    shape = rounded_rectangle(
        card, 2, 2, CARD_WIDTH - 2, CARD_HEIGHT - 2, CARD_CORNER, fill=color, outline=""
    )
    draw_sticker(card, CARD_WIDTH // 2, 80)
    card.create_text(
        CARD_WIDTH // 2, 164, text=title, fill="white",
        font=("Helvetica", 19, "bold"), width=CARD_WIDTH - 40, justify="center",
    )
    card.create_text(
        CARD_WIDTH // 2, 232, text=description, fill="white",
        font=("Helvetica", 12), width=CARD_WIDTH - 50, justify="center",
    )

    card.bind("<Button-1>", lambda event: command())
    card.bind("<Enter>", lambda event: card.itemconfig(shape, fill=hover_color))
    card.bind("<Leave>", lambda event: card.itemconfig(shape, fill=color))
    return card


class ScrollArea(tk.Frame):
    """A frame that scrolls up and down when it has more inside than fits."""

    def __init__(self, parent):
        super().__init__(parent, bg=BG)
        self.canvas = tk.Canvas(self, bg=BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        # The inner frame holds the cards. The canvas lets it scroll.
        self.inner = tk.Frame(self.canvas, bg=BG)
        self.window = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.inner.bind(
            "<Configure>",
            lambda event: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )
        self.canvas.bind(
            "<Configure>",
            lambda event: self.canvas.itemconfig(self.window, width=event.width),
        )

        # Mouse wheel and trackpad scrolling.
        self.canvas.bind_all("<MouseWheel>", self.on_mousewheel)

    def on_mousewheel(self, event):
        if not self.canvas.winfo_exists():   # this screen was closed
            return
        # Mac sends small numbers, Windows sends multiples of 120.
        step = -event.delta if abs(event.delta) < 120 else -event.delta // 120
        self.canvas.yview_scroll(step, "units")

    def scroll_to_top(self):
        self.canvas.yview_moveto(0)
