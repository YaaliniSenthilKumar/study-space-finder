"""The availability screen: pick a building, day, and time to see how busy
each study room usually is."""
from datetime import datetime
import tkinter as tk

from data import (
    DAY_NAMES,
    best_summary_lines,
    filter_by_building,
    hour_label,
    load_readings,
    load_spaces,
    quietest_space,
    spaces_with_status,
    typical_counts,
)
from ui import (
    BAR_BG,
    BEST_BG,
    BEST_BORDER,
    BG,
    BLUE,
    BLUE_HOVER,
    CARD_BG,
    CARD_BORDER,
    MUTED,
    ORANGE,
    ORANGE_HOVER,
    STATUS_COLORS,
    TEXT,
    ScrollArea,
    build_header,
    make_button,
    make_picker,
)

ALL_BUILDINGS = "All buildings"
COLUMNS = 2          # how many cards go side by side
BAR_WIDTH = 250      # width of the occupancy bar in pixels
TIME_LABELS = [hour_label(hour) for hour in range(24)]


class AvailabilityScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=BG)

        # Load the data once when the screen opens.
        self.spaces = load_spaces()
        self.readings = load_readings()

        build_header(
            self,
            "Room availability",
            "How busy each room usually is, based on the past two weeks",
            back_command=app.show_home,
        )
        self.build_controls()

        # Message line: how many rooms are showing.
        self.message = tk.Label(
            self, text="", bg=BG, fg=TEXT, font=("Helvetica", 14, "bold")
        )
        self.message.pack(padx=16, pady=(0, 4), anchor="w")

        # Summary box (only filled in when "Find best space" is clicked).
        self.summary = tk.Frame(self, bg=BG)
        self.summary.pack(fill="x", padx=16)

        # Scrollable area where the cards are drawn.
        self.scroll_area = ScrollArea(self)
        self.scroll_area.pack(padx=10, pady=4, fill="both", expand=True)
        self.results = self.scroll_area.inner
        for column in range(COLUMNS):
            self.results.columnconfigure(column, weight=1, uniform="cards")

        self.show_spaces()

    def build_controls(self):
        """The building, day, and time dropdowns, then the two buttons."""
        pickers = tk.Frame(self, bg=BG)
        pickers.pack(fill="x", padx=16, pady=(12, 4))

        # The day and time start on the current day and hour.
        now = datetime.now()
        buildings = [ALL_BUILDINGS] + sorted({space["building"] for space in self.spaces})
        self.building_box = make_picker(
            pickers, "Building:", buildings, 16, ALL_BUILDINGS, self.show_spaces
        )
        self.day_box = make_picker(
            pickers, "Day:", DAY_NAMES, 10, DAY_NAMES[now.weekday()], self.show_spaces
        )
        self.time_box = make_picker(
            pickers, "Time:", TIME_LABELS, 9, hour_label(now.hour), self.show_spaces
        )

        buttons = tk.Frame(self, bg=BG)
        buttons.pack(fill="x", padx=11, pady=(4, 8))
        make_button(buttons, "Show spaces", BLUE, BLUE_HOVER, self.show_spaces)
        make_button(buttons, "Find best space", ORANGE, ORANGE_HOVER, self.find_best)

    def when_text(self):
        """The chosen day and time as text, like 'on Friday at 1:00 PM'."""
        return f"on {self.day_box.get()} at {self.time_box.get()}"

    def chosen_items(self):
        """The spaces in the chosen building, with their usual count at the chosen time."""
        weekday = DAY_NAMES.index(self.day_box.get())
        hour = TIME_LABELS.index(self.time_box.get())
        counts = typical_counts(self.readings, weekday, hour)
        items = spaces_with_status(self.spaces, counts)
        return filter_by_building(items, self.building_box.get())

    def show_spaces(self):
        """Show every space in the chosen building at the chosen time."""
        items = self.chosen_items()
        self.clear_summary()
        self.message.config(
            text=f"{len(items)} study rooms in {self.building_box.get()}, "
            f"usually {self.day_box.get()} at {self.time_box.get()}"
        )
        self.draw_cards(items)

    def find_best(self):
        """Highlight the quietest space and show a summary about it."""
        items = self.chosen_items()
        lines = best_summary_lines(items, self.when_text())
        if not lines:
            self.message.config(text="No spaces to show.")
            return

        best = quietest_space(items)
        self.message.config(
            text=f"{len(items)} study rooms in {self.building_box.get()}, "
            f"usually {self.day_box.get()} at {self.time_box.get()}"
        )
        self.draw_summary(lines)
        self.draw_cards(items, highlight=best["name"])

    def clear_summary(self):
        for widget in self.summary.winfo_children():
            widget.destroy()

    def draw_summary(self, lines):
        """Fill the summary box: bold heading, then one line per detail."""
        self.clear_summary()
        box = tk.Frame(
            self.summary,
            bg=BEST_BG,
            highlightthickness=2,
            highlightbackground=BEST_BORDER,
        )
        box.pack(fill="x", pady=(0, 6))
        for index, line in enumerate(lines):
            if index == 0:
                font, color, pad = ("Helvetica", 15, "bold"), TEXT, (10, 4)
            elif line.startswith(("Overall", "Next best")):
                font, color, pad = ("Helvetica", 12), MUTED, (2, 2)
            else:
                font, color, pad = ("Helvetica", 12), TEXT, (0, 0)
            tk.Label(
                box, text=line, bg=BEST_BG, fg=color, font=font, anchor="w",
                justify="left", wraplength=700,
            ).pack(fill="x", padx=14, pady=pad)
        tk.Frame(box, bg=BEST_BG, height=8).pack()

    def draw_cards(self, items, highlight=None):
        """Clear the area and draw one card per space."""
        for widget in self.results.winfo_children():
            widget.destroy()

        for index, item in enumerate(items):
            row, column = divmod(index, COLUMNS)
            is_best = item["name"] == highlight
            self.draw_card(item, is_best).grid(
                row=row, column=column, padx=6, pady=6, sticky="nsew"
            )
        self.scroll_area.scroll_to_top()

    def draw_card(self, item, is_best):
        """Build one card: color stripe, name, details, status badge, and bar."""
        color = STATUS_COLORS[item["status"]]
        bg = BEST_BG if is_best else CARD_BG

        card = tk.Frame(
            self.results,
            bg=bg,
            highlightthickness=3 if is_best else 1,
            highlightbackground=BEST_BORDER if is_best else CARD_BORDER,
        )

        # Colored stripe down the left side shows the status at a glance.
        tk.Frame(card, bg=color, width=8).pack(side="left", fill="y")

        body = tk.Frame(card, bg=bg)
        body.pack(side="left", fill="both", expand=True, padx=12, pady=10)

        tk.Label(
            body, text=item["name"], bg=bg, fg=TEXT, font=("Helvetica", 14, "bold")
        ).pack(anchor="w")
        tk.Label(
            body,
            text=f"{item['building']}, {item['floor']}  |  {item['noise_level']}",
            bg=bg,
            fg=MUTED,
            font=("Helvetica", 11),
        ).pack(anchor="w", pady=(0, 6))

        # Status badge on the left, count on the right.
        line = tk.Frame(body, bg=bg)
        line.pack(fill="x", pady=(0, 6))
        tk.Label(
            line,
            text=item["status"],
            bg=color,
            fg="white",
            font=("Helvetica", 11, "bold"),
            padx=10,
            pady=2,
        ).pack(side="left")
        tk.Label(
            line,
            text=f"{item['count']} / {item['capacity']} people",
            bg=bg,
            fg=TEXT,
            font=("Helvetica", 12),
        ).pack(side="right")

        # Bar showing how full the space is.
        fraction = min(item["count"] / item["capacity"], 1.0)
        bar = tk.Canvas(
            body, width=BAR_WIDTH, height=8, bg=BAR_BG, highlightthickness=0
        )
        bar.create_rectangle(0, 0, BAR_WIDTH * fraction, 8, fill=color, width=0)
        bar.pack(anchor="w")

        return card
