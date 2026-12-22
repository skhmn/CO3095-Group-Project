"""Purchase orders module, SUP4 to SUP7."""
import json
import os
from datetime import date

ORDERS_FILE = "data/purchase_orders.json"


def load_purchase_orders(file_path: str) -> list:
    """Load all purchase orders from the text file."""
    if not os.path.exists(file_path):
        return []
    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def save_purchase_orders(orders: list, file_path: str) -> None:
    """Save all purchase orders to the text file."""
    folder = os.path.dirname(file_path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(orders, file, indent=4)


def create_purchase_order(orders: list, suppliers: list, products: list,
                          supplier_id: str, items: list) -> tuple:
    """SUP4, Create a purchase order.

    Returns (True, order) or (False, error).
    """
    supplier = None
    for item in suppliers:
        if item["supplier_id"] == supplier_id:
            supplier = item
    if supplier is None:
        return False, "Supplier not found"
    if not supplier["active"]:
        return False, "Supplier is not active"
    if len(items) == 0:
        return False, "The order needs at least one product"
    order_items = []
    used_ids = []
    total = 0
    for line in items:
        product = None
        for p in products:
            if p["product_id"] == line["product_id"]:
                product = p
        if product is None or not product["active"]:
            return False, "Product not found: " + line["product_id"]
        if line["product_id"] in used_ids:
            return (False, "Product repeated in the order: " +
                    line["product_id"])
        if line["quantity"] <= 0:
            return False, "Quantity must be more than 0"
        used_ids.append(line["product_id"])
        order_items.append({
            "product_id": product["product_id"],
            "quantity": line["quantity"],
            "unit_price": product["unit_price"]
        })
        total = total + line["quantity"] * product["unit_price"]
    order = {
        "order_id": "PO" + str(len(orders) + 1).zfill(3),
        "supplier_id": supplier_id,
        "items": order_items,
        "total": round(total, 2),
        "status": "PENDING",
        "created": str(date.today())
    }
    orders.append(order)
    return True, order


def reorder_suggestions(products: list, suppliers: list,
                        orders: list) -> list:
    """SUP5, Suggest which products need reordering and how many units."""
    pass


def approve_or_cancel_order(orders: list, order_id: str, action: str,
                            user_role: str) -> tuple:
    """SUP6, Approve or cancel a purchase order.

    Returns (True, order) or (False, error).
    """
    pass


def receive_delivery(orders: list, products: list, order_id: str,
                     received_items: dict) -> tuple:
    """SUP7, Receive a purchase order delivery and update stock.

    Returns (True, order) or (False, error).
    """
    pass
