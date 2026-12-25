"""Purchase orders module, SUP4 to SUP7."""
import json
import os
from datetime import date
from stock_control.inventory import is_low_stock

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
    high = []
    medium = []
    low = []
    for product in products:
        if not product["active"]:
            continue
        if not is_low_stock(product):
            continue
        pending = 0
        for order in orders:
            if order["status"] in ("PENDING", "APPROVED", "PARTIAL"):
                for line in order["items"]:
                    if line["product_id"] == product["product_id"]:
                        pending = pending + line["quantity"] - line.get("received", 0)
        stock = product["quantity"] + pending
        suggested = product["reorder_level"] * 2 - stock
        if suggested <= 0:
            continue
        supplier = None
        for item in suppliers:
            if item["supplier_id"] == product["supplier_id"]:
                supplier = item
        note = ""
        if supplier is None:
            note = "No supplier"
        elif not supplier["active"]:
            note = "Supplier inactive"
        suggestion = {
            "product_id": product["product_id"],
            "name": product["name"],
            "quantity": product["quantity"],
            "pending": pending,
            "suggested": suggested,
            "supplier_id": product["supplier_id"],
            "urgency": "",
            "note": note
        }
        if product["quantity"] == 0:
            suggestion["urgency"] = "HIGH"
            high.append(suggestion)
        elif product["quantity"] < product["reorder_level"] / 2:
            suggestion["urgency"] = "MEDIUM"
            medium.append(suggestion)
        else:
            suggestion["urgency"] = "LOW"
            low.append(suggestion)
    return high + medium + low


def approve_or_cancel_order(orders: list, order_id: str, action: str,
                            user_role: str) -> tuple:
    """SUP6, Approve or cancel a purchase order.
    Returns (True, order) or (False, error).
    """
    order = None
    for item in orders:
        if item["order_id"] == order_id:
            order = item
    if order is None:
        return False, "Order not found"
    if action != "approve" and action != "cancel":
        return False, "Action must be approve or cancel"
    if order["status"] == "CANCELLED":
        return False, "Order is already cancelled"
    if order["status"] == "RECEIVED":
        return False, "Order has already been received"
    if action == "approve":
        if user_role != "manager":
            return False, "Only managers can approve orders"
        if order["status"] == "APPROVED":
            return False, "Order is already approved"
        order["status"] = "APPROVED"
    else:
        if order["status"] == "APPROVED" and user_role != "manager":
            return False, "Only managers can cancel approved orders"
        order["status"] = "CANCELLED"
    order["updated"] = str(date.today())
    return True, order


def receive_delivery(orders: list, products: list, order_id: str,
                     received_items: dict) -> tuple:
    """SUP7, Receive a purchase order delivery and update stock.
    Returns (True, order) or (False, error).
    """
    order = None
    for item in orders:
        if item["order_id"] == order_id:
            order = item
    if order is None:
        return False, "Order not found"
    if order["status"] != "APPROVED" and order["status"] != "PARTIAL":
        return False, "Only approved orders can be received"
    if len(received_items) == 0:
        return False, "No products received"
    to_apply = []
    for product_id, quantity in received_items.items():
        line = None
        for item in order["items"]:
            if item["product_id"] == product_id:
                line = item
        if line is None:
            return False, "Product not in this order: " + product_id
        if quantity <= 0:
            return False, "Quantity must be more than 0"
        missing = line["quantity"] - line.get("received", 0)
        if quantity > missing:
            return False, "More units than ordered: " + product_id
        product = None
        for p in products:
            if p["product_id"] == product_id:
                product = p
        if product is None:
            return False, "Product not found: " + product_id
        to_apply.append([line, product, quantity])
    for line, product, quantity in to_apply:
        line["received"] = line.get("received", 0) + quantity
        product["quantity"] = product["quantity"] + quantity
    complete = True
    for line in order["items"]:
        if line.get("received", 0) < line["quantity"]:
            complete = False
    if complete:
        order["status"] = "RECEIVED"
        order["received_date"] = str(date.today())
    else:
        order["status"] = "PARTIAL"
    return True, order
