"""Tests for bookings.py. Run with:  python3 -m unittest test_bookings.py"""
import os
import tempfile
import unittest

from bookings import (
    book_room,
    cancel_booking,
    is_bookable,
    is_room_free,
    load_bookings,
    times_overlap,
)


class TestTimesOverlap(unittest.TestCase):
    def test_same_slot_overlaps(self):
        self.assertTrue(times_overlap(14, 2, 14, 2))

    def test_partial_overlap(self):
        self.assertTrue(times_overlap(14, 2, 15, 2))

    def test_back_to_back_does_not_overlap(self):
        self.assertFalse(times_overlap(14, 2, 16, 1))

    def test_far_apart_does_not_overlap(self):
        self.assertFalse(times_overlap(9, 1, 15, 1))


class TestIsBookable(unittest.TestCase):
    def test_bookable_room(self):
        self.assertTrue(is_bookable({"features": ["whiteboard", "bookable"]}))

    def test_open_space_is_not_bookable(self):
        self.assertFalse(is_bookable({"features": ["coffee nearby"]}))


class TestRoomFree(unittest.TestCase):
    def setUp(self):
        self.bookings = [
            {"room": "A", "date": "2026-12-01", "start_hour": 14, "hours": 2, "code": "RM-1"}
        ]

    def test_overlapping_time_is_not_free(self):
        self.assertFalse(is_room_free(self.bookings, "A", "2026-12-01", 15, 1))

    def test_right_after_is_free(self):
        self.assertTrue(is_room_free(self.bookings, "A", "2026-12-01", 16, 1))

    def test_other_day_is_free(self):
        self.assertTrue(is_room_free(self.bookings, "A", "2026-12-02", 14, 2))

    def test_other_room_is_free(self):
        self.assertTrue(is_room_free(self.bookings, "B", "2026-12-01", 14, 2))


class TestBookRoom(unittest.TestCase):
    def setUp(self):
        folder = tempfile.mkdtemp()
        self.path = os.path.join(folder, "bookings.json")

    def test_no_file_means_no_bookings(self):
        self.assertEqual(load_bookings(self.path), [])

    def test_booking_is_saved_with_a_code(self):
        booking = book_room("A", "2026-12-01", 14, 2, self.path)
        self.assertTrue(booking["code"].startswith("RM-"))
        self.assertEqual(load_bookings(self.path), [booking])

    def test_booking_has_no_name_field(self):
        booking = book_room("A", "2026-12-01", 14, 2, self.path)
        self.assertEqual(
            set(booking), {"room", "date", "start_hour", "hours", "code"}
        )

    def test_double_booking_is_refused(self):
        book_room("A", "2026-12-01", 14, 2, self.path)
        with self.assertRaises(ValueError):
            book_room("A", "2026-12-01", 15, 1, self.path)

    def test_too_early_is_refused(self):
        with self.assertRaises(ValueError):
            book_room("A", "2026-12-01", 6, 1, self.path)

    def test_running_past_closing_is_refused(self):
        with self.assertRaises(ValueError):
            book_room("A", "2026-12-01", 21, 2, self.path)

    def test_cancel_removes_the_booking(self):
        booking = book_room("A", "2026-12-01", 14, 2, self.path)
        removed = cancel_booking(booking["code"], self.path)
        self.assertEqual(removed, booking)
        self.assertEqual(load_bookings(self.path), [])

    def test_cancel_frees_the_time_slot(self):
        booking = book_room("A", "2026-12-01", 14, 2, self.path)
        cancel_booking(booking["code"], self.path)
        book_room("A", "2026-12-01", 14, 2, self.path)    # works again

    def test_cancel_ignores_case_and_spaces(self):
        booking = book_room("A", "2026-12-01", 14, 2, self.path)
        cancel_booking("  " + booking["code"].lower() + " ", self.path)
        self.assertEqual(load_bookings(self.path), [])

    def test_cancel_unknown_code_raises_error(self):
        with self.assertRaises(ValueError):
            cancel_booking("RM-0000", self.path)

    def test_cancel_only_removes_that_booking(self):
        first = book_room("A", "2026-12-01", 9, 1, self.path)
        second = book_room("B", "2026-12-01", 9, 1, self.path)
        cancel_booking(first["code"], self.path)
        self.assertEqual(load_bookings(self.path), [second])


if __name__ == "__main__":
    unittest.main()
