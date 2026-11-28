"""Room booking logic. Bookings are saved in bookings.json.

A booking stores only the room, the date, the time, and a code. It never
stores a name, so nothing about an individual student is saved.
"""
import json
import random
from datetime import date, timedelta

from data import hour_label

BOOKINGS_FILE = "bookings.json"
OPEN_HOUR = 8       # rooms can be booked from 8 AM
CLOSE_HOUR = 22     # and must be finished by 10 PM
DAYS_AHEAD = 7      # how many days ahead people can book


def is_bookable(space):
    """Only rooms with the 'bookable' feature can be reserved."""
    return "bookable" in space["features"]


def upcoming_dates(days=DAYS_AHEAD):
    """Today and the next days, as date objects."""
    today = date.today()
    return [today + timedelta(days=offset) for offset in range(days)]


def load_bookings(path=BOOKINGS_FILE):
    """Read all bookings. If the file doesn't exist yet, there are none."""
    try:
        with open(path) as f:
            return json.load(f)
    except FileNotFoundError:
        return []


def save_bookings(bookings, path=BOOKINGS_FILE):
    """Write all bookings to the file."""
    with open(path, "w") as f:
        json.dump(bookings, f, indent=2)


def times_overlap(start_a, hours_a, start_b, hours_b):
    """True if two time slots on the same day share any time."""
    return start_a < start_b + hours_b and start_b < start_a + hours_a


def is_room_free(bookings, room_name, date_text, start_hour, hours):
    """True if nobody has booked this room during this time slot."""
    for booking in bookings:
        same_slot = booking["room"] == room_name and booking["date"] == date_text
        if same_slot and times_overlap(
            start_hour, hours, booking["start_hour"], booking["hours"]
        ):
            return False
    return True


def make_code(bookings):
    """Make a booking code like RM-4821 that no other booking is using."""
    used = {booking["code"] for booking in bookings}
    while True:
        code = f"RM-{random.randint(1000, 9999)}"
        if code not in used:
            return code


def cancel_booking(code, path=BOOKINGS_FILE):
    """Cancel the booking with this code. Returns the booking that was removed.

    Raises ValueError if no booking has that code.
    """
    code = code.strip().upper()
    bookings = load_bookings(path)
    for booking in bookings:
        if booking["code"] == code:
            bookings.remove(booking)
            save_bookings(bookings, path)
            return booking
    raise ValueError("No booking found with that code.")


def book_room(room_name, date_text, start_hour, hours, path=BOOKINGS_FILE):
    """Book a room and save it. Returns the new booking.

    Raises ValueError if the time is outside opening hours or already taken.
    """
    if start_hour < OPEN_HOUR or start_hour + hours > CLOSE_HOUR:
        raise ValueError(
            f"Rooms can only be booked from {hour_label(OPEN_HOUR)} "
            f"to {hour_label(CLOSE_HOUR)}."
        )

    bookings = load_bookings(path)
    if not is_room_free(bookings, room_name, date_text, start_hour, hours):
        raise ValueError("That room is already booked at that time.")

    booking = {
        "room": room_name,
        "date": date_text,
        "start_hour": start_hour,
        "hours": hours,
        "code": make_code(bookings),
    }
    bookings.append(booking)
    save_bookings(bookings, path)
    return booking
