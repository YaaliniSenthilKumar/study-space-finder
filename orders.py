"""Food ordering logic: shops, menus, totals, and delivery time estimates."""
import json
import math

from data import floor_number

SHOPS_FILE = "shops.json"
DELIVERY_BASE_SECONDS = 90         # handing the order to a runner and setting off
DELIVERY_SECONDS_PER_FLOOR = 45    # extra time for each floor between the shop and the room
EXTRA_ITEM_SECONDS = 20            # each extra item adds a little preparing time


def load_shops(path=SHOPS_FILE):
    """Read the shops. Returns {building name: [shop, shop, ...]}."""
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def cart_count(cart):
    """How many items are in the cart. The cart is {item name: quantity}."""
    return sum(cart.values())


def cart_total(shop, cart):
    """The total price of the cart, in dollars."""
    prices = {item["name"]: item["price"] for item in shop["menu"]}
    return round(sum(prices[name] * quantity for name, quantity in cart.items()), 2)


def prep_seconds(shop, cart):
    """How long the shop needs to make the order.

    The slowest item sets the time, and each extra item adds a little more.
    """
    if not cart:
        return 0
    minutes = {item["name"]: item["prep_minutes"] for item in shop["menu"]}
    slowest = max(minutes[name] for name in cart) * 60
    return slowest + (cart_count(cart) - 1) * EXTRA_ITEM_SECONDS


def delivery_seconds(shop_floor, room_floor):
    """How long the walk from the shop to the room takes."""
    floors_apart = abs(floor_number(shop_floor) - floor_number(room_floor))
    return DELIVERY_BASE_SECONDS + floors_apart * DELIVERY_SECONDS_PER_FLOOR


def order_stage(elapsed, prep, delivery):
    """Where the order is: 'preparing', 'delivering', or 'delivered'."""
    if elapsed < prep:
        return "preparing"
    if elapsed < prep + delivery:
        return "delivering"
    return "delivered"


def format_countdown(seconds):
    """Turn seconds into text like 06:12."""
    seconds = max(0, math.ceil(seconds))
    return f"{seconds // 60:02d}:{seconds % 60:02d}"


def new_order(shop, room, cart, now):
    """Make a record of an order that was just placed. 'now' is the time in seconds."""
    return {
        "shop": shop["name"],
        "where": f"{room['name']} ({room['building']}, {room['floor']})",
        "items": dict(cart),
        "total": cart_total(shop, cart),
        "started": now,
        "prep": prep_seconds(shop, cart),
        "delivery": delivery_seconds(shop["floor"], room["floor"]),
    }


def order_progress(order, now):
    """Return (seconds left, stage, how much is done from 0 to 1)."""
    elapsed = now - order["started"]
    total = order["prep"] + order["delivery"]
    remaining = max(0, total - elapsed)
    stage = order_stage(elapsed, order["prep"], order["delivery"])
    return remaining, stage, min(1.0, elapsed / total)
