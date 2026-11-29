"""Study Space Finder: a small app that helps Purdue students check how busy
study rooms are, and book group rooms.

Run it with:  python3 main.py
"""
import time
import tkinter as tk

from availability_screen import AvailabilityScreen
from booking_screen import BookingScreen
from order_screen import STAGE_TEXT, OrderScreen
from orders import format_countdown, order_progress
from stickers import (
    draw_bars,
    draw_books,
    draw_calendar,
    draw_cap,
    draw_bulb,
    draw_cup,
    draw_dots,
    draw_laptop,
    draw_mug,
    draw_pencil,
    draw_star,
)
from ui import (
    BG,
    BLUE,
    BLUE_HOVER,
    MUTED,
    ORANGE,
    ORANGE_HOVER,
    build_header,
    make_option_card,
)

BROWN = "#8a5a3b"
BROWN_HOVER = "#744a2f"


HOME_BG = "#dde4ff"
CONFETTI = ["#ffffff", "#b8c4ff", "#ffd6a5", "#ffb3c1", "#c7f0d8"]
BOTTOM_STICKERS = [
    (0.07, draw_books), (0.19, draw_star), (0.31, draw_mug), (0.43, draw_pencil),
    (0.57, draw_laptop), (0.69, draw_bulb), (0.81, draw_star), (0.93, draw_cap),
]
TOP_STICKERS = [
    (0.06, draw_cap), (0.15, draw_star), (0.85, draw_star), (0.94, draw_books),
]


class HomeScreen(tk.Frame):
    """The first screen: three equal-size choices on a decorated background."""

    def __init__(self, parent, app):
        super().__init__(parent, bg=HOME_BG)

        # The background picture is made first, so everything else sits on top of it.
        self.background = tk.Canvas(self, bg=HOME_BG, highlightthickness=0)
        self.background.place(x=0, y=0, relwidth=1, relheight=1)
        self.background.bind("<Configure>", self.draw_background)

        build_header(self, "Study Space Finder", "What would you like to do?")

        tk.Label(
            self,
            text="Only anonymous counts are stored. Bookings use a code, not your name.",
            bg=HOME_BG,
            fg=MUTED,
            font=("Helvetica", 11),
        ).pack(side="bottom", pady=16)

        choices = tk.Frame(self, bg=HOME_BG)
        choices.pack(expand=True)
        cards = [
            ("Check availability", "See how busy the study rooms are at any day and time.",
             BLUE, BLUE_HOVER, app.show_availability, draw_bars),
            ("Book a room", "Reserve a group or meeting room for up to 3 hours.",
             ORANGE, ORANGE_HOVER, app.show_booking, draw_calendar),
            ("Order coffee or snacks", "Get food from the shop in your building, brought to your room.",
             BROWN, BROWN_HOVER, app.show_order, draw_cup),
        ]
        for column, (title, text, color, hover, command, sticker) in enumerate(cards):
            make_option_card(choices, title, text, color, hover, command, sticker).grid(
                row=0, column=column, padx=22, pady=22
            )

    def draw_background(self, event):
        """Draw the confetti and stickers again whenever the window size changes."""
        canvas = self.background
        width, height = event.width, event.height
        canvas.delete("all")
        draw_dots(canvas, width, height, CONFETTI)
        for fraction, sticker in TOP_STICKERS:
            sticker(canvas, width * fraction, height * 0.2)
        canvas.create_text(
            width / 2, height * 0.2, text="Find a seat. Book a room. Grab a coffee.",
            fill=BLUE, font=("Helvetica", 16, "italic"),
        )
        for fraction, sticker in BOTTOM_STICKERS:
            sticker(canvas, width * fraction, height * 0.84)


class App:
    """Keeps track of which screen is showing and switches between them.

    It also keeps the current food order, so the order is not lost when you
    leave the ordering screen. A small box in the corner shows the countdown.
    """

    def __init__(self, root):
        self.root = root
        root.title("Study Space Finder")
        root.geometry("820x780")
        root.configure(bg=BG)
        self.screen = None
        self.order = None        # the food order on its way, or None
        self.order_box = None    # the small box in the corner
        self.show_home()
        self.tick()

    def show(self, screen_class):
        """Remove the current screen and show a new one."""
        if self.screen is not None:
            self.screen.destroy()
        self.screen = screen_class(self.root, self)
        self.screen.pack(fill="both", expand=True)
        if self.order_box is not None:
            self.order_box.tkraise()       # keep the corner box on top

    def show_home(self):
        self.show(HomeScreen)

    def show_availability(self):
        self.show(AvailabilityScreen)

    def show_booking(self):
        self.show(BookingScreen)

    def show_order(self):
        self.show(OrderScreen)

    # ---------- the food order and the corner box ----------

    def start_order(self, order):
        self.order = order
        self.build_order_box()

    def cancel_order(self):
        """Forget the order and remove the corner box."""
        self.order = None
        if self.order_box is not None:
            self.order_box.destroy()
            self.order_box = None
        if isinstance(self.screen, OrderScreen):
            self.show_order()      # redraw the menu

    def build_order_box(self):
        """The small box in the bottom-right corner."""
        box = tk.Frame(
            self.root, bg=BROWN, highlightthickness=2, highlightbackground="white", cursor="hand2"
        )
        box.place(relx=1.0, rely=1.0, x=-12, y=-12, anchor="se")
        tk.Label(box, text=self.order["shop"], bg=BROWN, fg="white",
                 font=("Helvetica", 11, "bold")).pack(padx=12, pady=(8, 0))
        self.box_time = tk.Label(box, text="", bg=BROWN, fg="white", font=("Helvetica", 22, "bold"))
        self.box_time.pack(padx=12)
        self.box_stage = tk.Label(box, text="", bg=BROWN, fg="#f3d9b1", font=("Helvetica", 11))
        self.box_stage.pack(padx=12)
        buttons = tk.Frame(box, bg=BROWN)
        buttons.pack(pady=(4, 8))
        for text, command in (("View", self.show_order), ("Cancel", self.cancel_order)):
            button = tk.Label(buttons, text=text, bg="white", fg=BROWN, cursor="hand2",
                              font=("Helvetica", 11, "bold"), padx=10, pady=2)
            button.pack(side="left", padx=4)
            button.bind("<Button-1>", lambda event, run=command: run())
        self.end_label = buttons.winfo_children()[1]
        self.order_box = box
        self.update_order_box()

    def update_order_box(self):
        remaining, stage, fraction = order_progress(self.order, time.time())
        self.box_time.config(text=format_countdown(remaining))
        self.box_stage.config(text=STAGE_TEXT[stage])
        self.end_label.config(text="Done" if stage == "delivered" else "Cancel")

    def tick(self):
        """Runs every second: refresh the corner box and the current screen."""
        if self.order is not None:
            self.update_order_box()
        if hasattr(self.screen, "on_tick"):
            self.screen.on_tick()
        self.root.after(1000, self.tick)


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
