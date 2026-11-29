"""Tests for data.py. Run with:  python3 -m unittest test_data.py"""
import unittest

from data import (
    best_summary_lines,
    filter_by_building,
    hour_label,
    quietest_space,
    spaces_with_status,
    typical_counts,
)


def make_space(name, building, capacity):
    return {
        "name": name,
        "building": building,
        "floor": "1st floor",
        "capacity": capacity,
        "noise_level": "quiet",
        "computers": 0,
        "features": ["whiteboard"],
    }


class TestHourLabel(unittest.TestCase):
    def test_midnight(self):
        self.assertEqual(hour_label(0), "12:00 AM")

    def test_morning(self):
        self.assertEqual(hour_label(9), "9:00 AM")

    def test_noon(self):
        self.assertEqual(hour_label(12), "12:00 PM")

    def test_afternoon(self):
        self.assertEqual(hour_label(13), "1:00 PM")


class TestTypicalCounts(unittest.TestCase):
    def test_averages_matching_day_and_hour_only(self):
        readings = [
            {"space": "A", "count": 10, "weekday": 0, "hour": 13},
            {"space": "A", "count": 20, "weekday": 0, "hour": 13},
            {"space": "A", "count": 99, "weekday": 1, "hour": 13},   # different day
            {"space": "A", "count": 77, "weekday": 0, "hour": 14},   # different hour
        ]
        self.assertEqual(typical_counts(readings, 0, 13), {"A": 15})

    def test_no_matching_readings_gives_empty(self):
        self.assertEqual(typical_counts([], 0, 13), {})


class TestSpacesAndSummary(unittest.TestCase):
    def setUp(self):
        spaces = [
            make_space("Room A", "WALC", 100),
            make_space("Room B", "WALC", 100),
            make_space("Room C", "Hicks", 100),
        ]
        counts = {"Room A": 10, "Room B": 90}    # Room C has no reading, so 0
        self.items = spaces_with_status(spaces, counts)

    def test_status_is_added(self):
        statuses = {item["name"]: item["status"] for item in self.items}
        self.assertEqual(
            statuses, {"Room A": "Quiet", "Room B": "Full", "Room C": "Quiet"}
        )

    def test_filter_by_building(self):
        names = [item["name"] for item in filter_by_building(self.items, "WALC")]
        self.assertEqual(names, ["Room A", "Room B"])

    def test_all_buildings_keeps_everything(self):
        self.assertEqual(len(filter_by_building(self.items, "All buildings")), 3)

    def test_quietest_space(self):
        self.assertEqual(quietest_space(self.items)["name"], "Room C")

    def test_quietest_space_of_nothing(self):
        self.assertIsNone(quietest_space([]))

    def test_summary_mentions_best_room_and_time(self):
        lines = best_summary_lines(self.items, "on Friday at 1:00 PM")
        self.assertEqual(lines[0], "Best on Friday at 1:00 PM: Room C")
        self.assertIn("2 of 3 study rooms usually have space", lines[5])

    def test_summary_of_nothing_is_empty(self):
        self.assertEqual(best_summary_lines([]), [])


if __name__ == "__main__":
    unittest.main()
