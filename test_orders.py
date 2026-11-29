"""Tests for orders.py. Run with:  python3 -m unittest test_orders.py"""
import unittest

from data import floor_number, load_spaces
from orders import (
    cart_count,
    cart_total,
    delivery_seconds,
    format_countdown,
    load_shops,
    new_order,
    order_progress,
    order_stage,
    prep_seconds,
)

SHOP = {
    "name": "Test Shop",
    "floor": "1st floor",
    "menu": [
        {"name": "Coffee", "price": 2.50, "prep_minutes": 1},
        {"name": "Pizza", "price": 8.00, "prep_minutes": 10},
    ],
}


class TestCart(unittest.TestCase):
    def test_total(self):
        self.assertEqual(cart_total(SHOP, {"Coffee": 2, "Pizza": 1}), 13.00)

    def test_empty_cart_total_is_zero(self):
        self.assertEqual(cart_total(SHOP, {}), 0)

    def test_count(self):
        self.assertEqual(cart_count({"Coffee": 2, "Pizza": 1}), 3)


class TestTimes(unittest.TestCase):
    def test_slowest_item_sets_prep_time(self):
        self.assertEqual(prep_seconds(SHOP, {"Pizza": 1}), 600)

    def test_extra_items_add_time(self):
        self.assertEqual(prep_seconds(SHOP, {"Coffee": 2, "Pizza": 1}), 600 + 2 * 20)

    def test_empty_cart_has_no_prep(self):
        self.assertEqual(prep_seconds(SHOP, {}), 0)

    def test_more_floors_take_longer(self):
        near = delivery_seconds("1st floor", "1st floor")
        far = delivery_seconds("1st floor", "3rd floor")
        self.assertGreater(far, near)

    def test_stages(self):
        self.assertEqual(order_stage(10, 60, 30), "preparing")
        self.assertEqual(order_stage(70, 60, 30), "delivering")
        self.assertEqual(order_stage(90, 60, 30), "delivered")

    def test_countdown_text(self):
        self.assertEqual(format_countdown(372), "06:12")
        self.assertEqual(format_countdown(0), "00:00")
        self.assertEqual(format_countdown(-5), "00:00")
        self.assertEqual(format_countdown(59.2), "01:00")   # rounds up


ROOM = {"name": "Room A", "building": "PMU", "floor": "1st floor"}


class TestOrderRecord(unittest.TestCase):
    def test_new_order_has_the_details(self):
        order = new_order(SHOP, ROOM, {"Coffee": 2}, 1000)
        self.assertEqual(order["shop"], "Test Shop")
        self.assertEqual(order["total"], 5.00)
        self.assertEqual(order["items"], {"Coffee": 2})
        self.assertEqual(order["started"], 1000)

    def test_progress_at_the_start(self):
        order = new_order(SHOP, ROOM, {"Pizza": 1}, 1000)
        remaining, stage, fraction = order_progress(order, 1000)
        self.assertEqual(remaining, order["prep"] + order["delivery"])
        self.assertEqual(stage, "preparing")
        self.assertEqual(fraction, 0)

    def test_progress_counts_down_each_second(self):
        order = new_order(SHOP, ROOM, {"Pizza": 1}, 1000)
        first, _, _ = order_progress(order, 1010)
        second, _, _ = order_progress(order, 1011)
        self.assertEqual(first - second, 1)

    def test_progress_at_the_end(self):
        order = new_order(SHOP, ROOM, {"Coffee": 1}, 1000)
        remaining, stage, fraction = order_progress(order, 5000)
        self.assertEqual((remaining, stage, fraction), (0, "delivered", 1.0))


class TestFloorNumber(unittest.TestCase):
    def test_floors(self):
        self.assertEqual(floor_number("2nd floor"), 2)
        self.assertEqual(floor_number("Basement"), 0)
        self.assertEqual(floor_number("Ground floor"), 0)


class TestShopData(unittest.TestCase):
    def test_every_building_has_a_shop(self):
        shops = load_shops()
        buildings = {space["building"] for space in load_spaces()}
        for building in buildings:
            self.assertTrue(shops.get(building), f"{building} has no shop")

    def test_every_shop_has_menu_items_with_prices(self):
        for building, shop_list in load_shops().items():
            for shop in shop_list:
                self.assertTrue(shop["menu"])
                for item in shop["menu"]:
                    self.assertGreater(item["price"], 0)
                    self.assertGreater(item["prep_minutes"], 0)


if __name__ == "__main__":
    unittest.main()
