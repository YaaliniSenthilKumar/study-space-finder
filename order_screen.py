"""The ordering screen: pick your building and room, pick a shop, choose food,
and watch a live countdown until it arrives.

The order itself is kept in the App (app.order), so it is still there when
you leave this screen and come back.
"""
import time
import tkinter as tk

from data import filter_by_building, load_spaces
from orders import cart_count, cart_total, load_shops, new_order, order_progress, format_countdown
from ui import (
    BAR_BG,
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
    SUCCESS_BORDER,
    TEXT,
    ScrollArea,
    build_header,
    make_button,
    make_picker,
)

BROWN = "#8a5a3b"
BAR_WIDTH = 520
STAGE_TEXT = {
    "preparing": "Preparing your order",
    "delivering": "On the way to your room",
    "delivered": "Delivered! Enjoy!",
}


class OrderScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=BG)
        self.app = app
        self.shops = load_shops()
        self.spaces = load_spaces()
        self.cart = {}              # item name -> quantity
        self.quantity_labels = {}   # item name -> the label showing its quantity
        self.tracking = False       # True while the countdown card is showing

        build_header(
            self,
            "Order coffee or snacks",
            "Demo only: no real orders are placed",
            back_command=app.show_home,
        )

        self.pickers = tk.Frame(self, bg=BG)
        self.pickers.pack(fill="x", padx=16, pady=12)
        buildings = sorted(self.shops)
        self.building_box = make_picker(
            self.pickers, "Building:", buildings, 13, buildings[0], self.on_building_changed
        )
        self.room_box = make_picker(self.pickers, "Room:", [], 24, "", lambda: None)
        self.shop_box = make_picker(self.pickers, "Shop:", [], 24, "", self.on_shop_changed)

        self.body = tk.Frame(self, bg=BG)
        self.body.pack(fill="both", expand=True)

        self.fill_lists()
        if app.order is not None:
            self.show_tracking()      # an order is already on its way
        else:
            self.show_menu()

    # ---------- choosing a place and a shop ----------

    def current_shop(self):
        for shop in self.shops[self.building_box.get()]:
            if shop["name"] == self.shop_box.get():
                return shop

    def current_room(self):
        for space in self.spaces:
            if space["name"] == self.room_box.get():
                return space

    def fill_lists(self):
        """Fill the room and shop lists for the chosen building."""
        building = self.building_box.get()
        rooms = [space["name"] for space in filter_by_building(self.spaces, building)]
        self.room_box.config(values=rooms)
        self.room_box.set(rooms[0])
        shop_names = [shop["name"] for shop in self.shops[building]]
        self.shop_box.config(values=shop_names)
        self.shop_box.set(shop_names[0])

    def on_building_changed(self):
        self.fill_lists()
        self.on_shop_changed()

    def on_shop_changed(self):
        self.cart = {}
        self.show_menu()

    def clear_body(self):
        for widget in self.body.winfo_children():
            widget.destroy()

    # ---------- the menu ----------

    def show_menu(self):
        """Draw the shop's menu with + and - buttons."""
        self.tracking = False
        self.clear_body()
        self.pickers.pack(fill="x", padx=16, pady=12, before=self.body)
        shop = self.current_shop()

        tk.Label(
            self.body, text=shop["name"], bg=BG, fg=TEXT, font=("Helvetica", 18, "bold")
        ).pack(anchor="w", padx=16)
        note = f"{shop['floor']}  |  {shop['description']}"
        tk.Label(
            self.body, text=note, bg=BG, fg=MUTED, font=("Helvetica", 11),
            wraplength=720, justify="left",
        ).pack(anchor="w", padx=16, pady=(0, 6))

        # The bottom bar is packed first so it stays visible while the menu scrolls.
        bottom = tk.Frame(self.body, bg=BG)
        bottom.pack(side="bottom", fill="x", padx=16, pady=10)
        self.total_label = tk.Label(
            bottom, text="", bg=BG, fg=TEXT, font=("Helvetica", 15, "bold")
        )
        self.total_label.pack(side="left")
        self.error_label = tk.Label(bottom, text="", bg=BG, fg=ERROR, font=("Helvetica", 12))
        self.error_label.pack(side="left", padx=10)
        make_button(bottom, "Place order", ORANGE, ORANGE_HOVER, self.place_order, side="right")

        scroll = ScrollArea(self.body)
        scroll.pack(fill="both", expand=True, padx=10)

        self.quantity_labels = {}
        for item in shop["menu"]:
            self.draw_menu_row(scroll.inner, item)
        self.update_total()

    def draw_menu_row(self, parent, item):
        row = tk.Frame(
            parent, bg=CARD_BG, highlightthickness=1, highlightbackground=CARD_BORDER
        )
        row.pack(fill="x", padx=6, pady=4)

        words = tk.Frame(row, bg=CARD_BG)
        words.pack(side="left", padx=14, pady=8)
        tk.Label(
            words, text=item["name"], bg=CARD_BG, fg=TEXT, font=("Helvetica", 14, "bold")
        ).pack(anchor="w")
        tk.Label(
            words,
            text=f"${item['price']:.2f}  |  about {item['prep_minutes']} min to make",
            bg=CARD_BG,
            fg=MUTED,
            font=("Helvetica", 11),
        ).pack(anchor="w")

        controls = tk.Frame(row, bg=CARD_BG)
        controls.pack(side="right", padx=14)
        self.small_button(controls, "-", lambda: self.change_quantity(item["name"], -1))
        quantity = tk.Label(
            controls, text="0", bg=CARD_BG, fg=TEXT, font=("Helvetica", 15, "bold"), width=3
        )
        quantity.pack(side="left")
        self.quantity_labels[item["name"]] = quantity
        self.small_button(controls, "+", lambda: self.change_quantity(item["name"], 1))

    def small_button(self, parent, text, command):
        button = tk.Label(
            parent, text=text, bg=BROWN, fg="white", font=("Helvetica", 15, "bold"),
            width=2, cursor="hand2",
        )
        button.pack(side="left")
        button.bind("<Button-1>", lambda event: command())

    def change_quantity(self, name, change):
        quantity = max(0, self.cart.get(name, 0) + change)
        if quantity == 0:
            self.cart.pop(name, None)
        else:
            self.cart[name] = quantity
        self.quantity_labels[name].config(text=str(quantity))
        self.error_label.config(text="")
        self.update_total()

    def update_total(self):
        total = cart_total(self.current_shop(), self.cart)
        self.total_label.config(text=f"{cart_count(self.cart)} items: ${total:.2f}")

    # ---------- placing the order and the live countdown ----------

    def place_order(self):
        if not self.cart:
            self.error_label.config(text="Add at least one item first.")
            return
        order = new_order(self.current_shop(), self.current_room(), self.cart, time.time())
        self.app.start_order(order)     # the App keeps it, so it is not lost
        self.show_tracking()

    def show_tracking(self):
        """The card with the countdown for the order that is on its way."""
        order = self.app.order
        self.tracking = True
        self.clear_body()
        self.pickers.pack_forget()

        box = tk.Frame(
            self.body, bg=CARD_BG, highlightthickness=2, highlightbackground=SUCCESS_BORDER
        )
        box.pack(fill="x", padx=16, pady=16)

        tk.Label(
            box, text=f"Order from {order['shop']}", bg=CARD_BG, fg=TEXT,
            font=("Helvetica", 17, "bold"),
        ).pack(anchor="w", padx=18, pady=(14, 0))
        tk.Label(
            box, text=f"Delivering to {order['where']}", bg=CARD_BG, fg=MUTED,
            font=("Helvetica", 12),
        ).pack(anchor="w", padx=18)
        for name, quantity in order["items"].items():
            tk.Label(
                box, text=f"{quantity} x {name}", bg=CARD_BG, fg=TEXT, font=("Helvetica", 13)
            ).pack(anchor="w", padx=18)
        tk.Label(
            box, text=f"Total: ${order['total']:.2f}", bg=CARD_BG, fg=TEXT,
            font=("Helvetica", 13, "bold"),
        ).pack(anchor="w", padx=18, pady=(4, 10))

        tk.Label(box, text="Arriving in", bg=CARD_BG, fg=MUTED, font=("Helvetica", 12)).pack()
        self.countdown_label = tk.Label(
            box, text="", bg=CARD_BG, fg=TEXT, font=("Helvetica", 48, "bold")
        )
        self.countdown_label.pack()
        self.stage_label = tk.Label(
            box, text="", bg=CARD_BG, fg=BROWN, font=("Helvetica", 15, "bold")
        )
        self.stage_label.pack(pady=(0, 8))

        self.bar = tk.Canvas(box, width=BAR_WIDTH, height=18, bg=BAR_BG, highlightthickness=0)
        self.bar.pack(pady=(0, 16))
        self.bar_fill = self.bar.create_rectangle(
            0, 0, 0, 18, fill=STATUS_COLORS["Quiet"], outline=""
        )

        buttons = tk.Frame(self.body, bg=BG)
        buttons.pack()
        self.end_button = make_button(buttons, "Cancel order", RED, RED_HOVER, self.finish_order)
        self.on_tick()

    def on_tick(self):
        """Called by the App every second to refresh the countdown card."""
        if not self.tracking or self.app.order is None:
            return
        remaining, stage, fraction = order_progress(self.app.order, time.time())
        self.countdown_label.config(text=format_countdown(remaining))
        self.stage_label.config(text=STAGE_TEXT[stage])
        self.bar.coords(self.bar_fill, 0, 0, BAR_WIDTH * fraction, 18)
        self.end_button.config(text="Done" if stage == "delivered" else "Cancel order")

    def finish_order(self):
        """Cancel the order (or clear it after it was delivered)."""
        self.app.cancel_order()     # this also redraws the menu screen
