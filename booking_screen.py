"""The booking screen: pick a building, date, start time, and length, then
book a free room."""
from datetime import date
import tkinter as tk

from bookings import (
    CLOSE_HOUR,
    OPEN_HOUR,
    book_room,
    cancel_booking,
    is_bookable,
    is_room_free,
    load_bookings,
    upcoming_dates,
)
from data import filter_by_building, hour_label, load_spaces
from ui import (
    BG,
    CARD_BG,
    CARD_BORDER,
    ERROR,
    MUTED,
    ORANGE,
    ORANGE_HOVER,
    RED,
    RED_HOVER,
    STATUS_COLORS,
    SUCCESS_BG,
    SUCCESS_BORDER,
    TEXT,
    ScrollArea,
    build_header,
    make_button,
    make_picker,
)

ALL_BUILDINGS = "All buildings"
COLUMNS = 2
DURATIONS = {"1 hour": 1, "2 hours": 2, "3 hours": 3}
SHOW_CHOICES = ["All rooms", "Available to book", "Booked", "Walk-in only"]
GREY = "#9aa0ad"


class BookingScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=BG)

        # Every room is listed. Only rooms marked "bookable" can be reserved.
        self.rooms = load_spaces()
        # Dropdown text -> the value we need: "Fri Nov 27" -> "2026-11-27", and so on.
        self.dates = {day.strftime("%a %b %d"): day.isoformat() for day in upcoming_dates()}
        self.start_times = {hour_label(hour): hour for hour in range(OPEN_HOUR, CLOSE_HOUR)}

        build_header(
            self,
            "Book a room",
            "Every room is listed. Group and meeting rooms can be reserved for up to 3 hours",
            back_command=app.show_home,
        )
        self.build_controls()
        self.build_cancel_row()

        # Message line: what is being shown, or an error.
        self.message = tk.Label(
            self, text="", bg=BG, fg=TEXT, font=("Helvetica", 14, "bold")
        )
        self.message.pack(padx=16, pady=(0, 4), anchor="w")

        # Confirmation box (filled in after a successful booking).
        self.confirmation = tk.Frame(self, bg=BG)
        self.confirmation.pack(fill="x", padx=16)

        # Scrollable area where the room cards are drawn.
        self.scroll_area = ScrollArea(self)
        self.scroll_area.pack(padx=10, pady=4, fill="both", expand=True)
        self.results = self.scroll_area.inner
        for column in range(COLUMNS):
            self.results.columnconfigure(column, weight=1, uniform="cards")

        self.refresh_rooms()

    def build_controls(self):
        """The building, date, start time, and length dropdowns."""
        pickers = tk.Frame(self, bg=BG)
        pickers.pack(fill="x", padx=16, pady=12)

        buildings = [ALL_BUILDINGS] + sorted({room["building"] for room in self.rooms})
        date_labels = list(self.dates)
        self.building_box = make_picker(
            pickers, "Building:", buildings, 14, ALL_BUILDINGS, self.on_choice_changed
        )
        self.date_box = make_picker(
            pickers, "Date:", date_labels, 11, date_labels[0], self.on_choice_changed
        )
        self.start_box = make_picker(
            pickers, "Start:", list(self.start_times), 9, hour_label(14), self.on_choice_changed
        )
        self.length_box = make_picker(
            pickers, "Length:", list(DURATIONS), 8, "1 hour", self.on_choice_changed
        )

        # A second row for the filter.
        filters = tk.Frame(self, bg=BG)
        filters.pack(fill="x", padx=16, pady=(0, 6))
        self.show_box = make_picker(
            filters, "Show:", SHOW_CHOICES, 16, SHOW_CHOICES[0], self.on_choice_changed
        )

    def build_cancel_row(self):
        """A box to type a booking code, and a button to cancel that booking."""
        row = tk.Frame(self, bg=BG)
        row.pack(fill="x", padx=16, pady=(0, 8))

        tk.Label(
            row, text="Cancel a booking:", bg=BG, fg=TEXT, font=("Helvetica", 13, "bold")
        ).pack(side="left", padx=(0, 6))
        self.code_entry = tk.Entry(
            row,
            width=11,
            bg="white",
            fg=TEXT,
            insertbackground=TEXT,
            font=("Helvetica", 13),
            relief="flat",
            highlightthickness=1,
            highlightbackground=CARD_BORDER,
        )
        self.code_entry.pack(side="left", padx=(0, 6))
        make_button(row, "Cancel booking", RED, RED_HOVER, self.cancel)
        tk.Label(
            row, text="Type your code, like RM-1234", bg=BG, fg=MUTED, font=("Helvetica", 11)
        ).pack(side="left", padx=6)

    def chosen_slot(self):
        """The chosen date (as text), start hour, and number of hours."""
        return (
            self.dates[self.date_box.get()],
            self.start_times[self.start_box.get()],
            DURATIONS[self.length_box.get()],
        )

    def set_message(self, text, error=False):
        self.message.config(text=text, fg=ERROR if error else TEXT)

    def on_choice_changed(self):
        """Called when any dropdown changes."""
        self.clear_confirmation()
        self.refresh_rooms()

    def refresh_rooms(self):
        """Redraw the room cards for the chosen date and time."""
        date_text, start, hours = self.chosen_slot()
        rooms = filter_by_building(self.rooms, self.building_box.get())

        for widget in self.results.winfo_children():
            widget.destroy()

        if start + hours > CLOSE_HOUR:
            self.set_message(
                f"Rooms close at {hour_label(CLOSE_HOUR)}. "
                "Pick an earlier start or a shorter booking.",
                error=True,
            )
            return

        # Work out each room's state: "available", "booked", or "walk-in".
        bookings = load_bookings()
        states = []
        for room in rooms:
            if not is_bookable(room):
                states.append((room, "walk-in"))
            elif is_room_free(bookings, room["name"], date_text, start, hours):
                states.append((room, "available"))
            else:
                states.append((room, "booked"))

        counts = {name: sum(1 for _, s in states if s == name)
                  for name in ("available", "booked", "walk-in")}
        wanted = {"Available to book": "available", "Booked": "booked", "Walk-in only": "walk-in"}
        choice = self.show_box.get()
        if choice != "All rooms":
            states = [(room, state) for room, state in states if state == wanted[choice]]

        self.set_message(
            f"{self.date_box.get()}, {hour_label(start)} to {hour_label(start + hours)}: "
            f"{counts['available']} available, {counts['booked']} booked, "
            f"{counts['walk-in']} walk-in only"
        )
        for index, (room, state) in enumerate(states):
            row, column = divmod(index, COLUMNS)
            self.draw_room_card(room, state).grid(
                row=row, column=column, padx=6, pady=6, sticky="nsew"
            )
        self.scroll_area.scroll_to_top()

    def book(self, room_name):
        """Book the room for the chosen time and show the confirmation."""
        date_text, start, hours = self.chosen_slot()
        try:
            booking = book_room(room_name, date_text, start, hours)
        except ValueError as error:
            self.set_message(str(error), error=True)
            return
        self.draw_confirmation(booking)
        self.refresh_rooms()

    def cancel(self):
        """Cancel the booking whose code was typed in the box."""
        try:
            booking = cancel_booking(self.code_entry.get())
        except ValueError as error:
            self.set_message(str(error), error=True)
            return
        self.code_entry.delete(0, "end")
        self.clear_confirmation()
        self.refresh_rooms()

        # Show the cancellation after the rooms are redrawn.
        day = date.fromisoformat(booking["date"]).strftime("%a %b %d")
        end = booking["start_hour"] + booking["hours"]
        self.set_message(
            f"Cancelled {booking['code']}: {booking['room']}, {day}, "
            f"{hour_label(booking['start_hour'])} to {hour_label(end)}"
        )

    def clear_confirmation(self):
        for widget in self.confirmation.winfo_children():
            widget.destroy()

    def draw_confirmation(self, booking):
        """Show a green box with the booking details and code."""
        self.clear_confirmation()
        box = tk.Frame(
            self.confirmation,
            bg=SUCCESS_BG,
            highlightthickness=2,
            highlightbackground=SUCCESS_BORDER,
        )
        box.pack(fill="x", pady=(0, 6))
        end = booking["start_hour"] + booking["hours"]
        lines = [
            ("Room booked!", ("Helvetica", 15, "bold"), TEXT),
            (
                f"{booking['room']}: {self.date_box.get()}, "
                f"{hour_label(booking['start_hour'])} to {hour_label(end)}",
                ("Helvetica", 12),
                TEXT,
            ),
            (f"Your booking code: {booking['code']}", ("Helvetica", 14, "bold"), TEXT),
            (
                "Keep this code. No name is saved with your booking.",
                ("Helvetica", 11),
                MUTED,
            ),
        ]
        for text, font, color in lines:
            tk.Label(
                box, text=text, bg=SUCCESS_BG, fg=color, font=font, anchor="w"
            ).pack(fill="x", padx=14, pady=(4, 0))
        tk.Frame(box, bg=SUCCESS_BG, height=8).pack()

    def draw_room_card(self, room, state):
        """Build one room card with an Available, Booked, or Walk-in badge."""
        colors = {
            "available": STATUS_COLORS["Quiet"],
            "booked": STATUS_COLORS["Full"],
            "walk-in": GREY,
        }
        labels = {"available": "Available", "booked": "Already booked", "walk-in": "Walk-in only"}
        color = colors[state]

        card = tk.Frame(
            self.results,
            bg=CARD_BG,
            highlightthickness=1,
            highlightbackground=CARD_BORDER,
        )
        tk.Frame(card, bg=color, width=8).pack(side="left", fill="y")

        body = tk.Frame(card, bg=CARD_BG)
        body.pack(side="left", fill="both", expand=True, padx=12, pady=10)

        tk.Label(
            body, text=room["name"], bg=CARD_BG, fg=TEXT, font=("Helvetica", 14, "bold")
        ).pack(anchor="w")
        tk.Label(
            body,
            text=f"{room['building']}, {room['floor']}  |  seats {room['capacity']}",
            bg=CARD_BG,
            fg=MUTED,
            font=("Helvetica", 11),
        ).pack(anchor="w")
        tk.Label(
            body,
            text=", ".join(room["features"]),
            bg=CARD_BG,
            fg=MUTED,
            font=("Helvetica", 11),
            justify="left",
            wraplength=280,
        ).pack(anchor="w", pady=(0, 8))

        line = tk.Frame(body, bg=CARD_BG)
        line.pack(fill="x")
        tk.Label(
            line,
            text=labels[state],
            bg=color,
            fg="white",
            font=("Helvetica", 11, "bold"),
            padx=10,
            pady=2,
        ).pack(side="left")
        if state == "available":
            make_button(
                line,
                "Book this room",
                ORANGE,
                ORANGE_HOVER,
                lambda name=room["name"]: self.book(name),
                side="right",
            )
        return card
