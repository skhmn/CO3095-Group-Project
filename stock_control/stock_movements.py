"""stock movements module, STK4-6
every change to a products stock level is saved as a movement
stored in JSON text file, data/movements.json
each movement is a dict
"""

import json
import os
from datetime import date

MOVEMENTS_FILE = "data/movements.json"

MAX_MOVEMENT_QUANTITY = 100000  # largest amount allowed in one movement
MAX_STOCK_LEVEL = 1000000  # largest stock a product can hold
MAX_REFERENCE_LENGTH = 20
REFERENCE_PREFIX = ("PO", "DN")  # purchase order, delivery note


# file i/o

def load_movements(file_path: str) -> list:
    """"load all movement from text file
    return empty list if file doesnt exist
    """
    if not os.path.exists(file_path):
        return []
    with open(file_path, encoding="utf-8") as f:
        return json.load(f)


def save_movements(movements: list, file_path: str) -> None:
    """save all movements to text file"""
    folder = os.path.dirname(file_path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(movements, f, indent=4)


# helpers

def _find_active_product(products: list, product_id: str):
    """returns active product with this ID or None"""
    for product in products:
        if product["product_id"] == product_id and product["active"]:
            return product
    return None


def _next_movement_id(movements: list) -> str:
    """returns next free movement id, format M0001, M0002 etc"""
    highest = 0
    for movement in movements:
        number = movement["movement_id"][1:]
        if number.isdigit():
            highest = max(highest, int(number))
    return f"M{highest + 1:04d}"


def _check_movement_quantity(value):
    """return (quantity, None) if whole number from 1 to max
    or (None, error) if not"""
    if isinstance(value, bool):
        return None, "Quantity must be a whole number."
    try:
        quantity = int(value)
    except (TypeError, ValueError):
        return None, "Quantity must be a whole number."
    if quantity != float(value):
        return None, "Quantity must be a whole number."
    if quantity < 1:
        return None, "Quantity must be atleast 1."
    if quantity > MAX_MOVEMENT_QUANTITY:
        return None, (f"Quantity must be {MAX_MOVEMENT_QUANTITY} "
                      "or less per movement.")
    return quantity, None


def _check_date(value):
    """return (date text, None) for valid date not in future
    or (None, error). no date = today"""
    if not value:
        return date.today().isoformat(), None
    try:
        when = date.fromisoformat(value)
    except (TypeError, ValueError):
        return None, "Date must be in format YYYY-MM-DD."
    if when > date.today():
        return None, "Date can't be in the future."
    return when.isoformat(), None


def _make_movement(movements, product, kind, quantity, reference, note,
                   user, when):
    """"build movement, add to list and return it"""
    movement = {
        "movement_id": _next_movement_id(movements),
        "product_id": product["product_id"],
        "type": kind,
        "quantity": quantity,
        "reference": reference,
        "note": note,
        "user": user,
        "date": when,
        "stock_after": product["quantity"],
    }
    movements.append(movement)
    return movement

# stk4


def record_incoming(products: list, movements: list, product_id: str,
                    quantity: int, user: str, reference: str = "",
                    when: str = "") -> tuple:
    """STK4, record incoming stock
    product must exist and not be removed
    quantity must be a whole number
    user is required
    reference optional,if given must start with PO or DN folowed by digits
    same refernce can't be recorded twice for same product,
    so that a delivery isnt counted twice
    new stock can't go above MAX_STOCK_LEVEL
    when is date, empty means today , not in future
    returns (True, movement) or (False, error).on error nothing changes
    """
    user = (user or "").strip()
    reference = (reference or "").strip().upper()

    product = _find_active_product(products, product_id)
    if product is None:
        return False, f"No product with ID '{product_id}'."
    quantity, error = _check_movement_quantity(quantity)
    if error:
        return False, error
    if not user:
        return False, "The user recording the stock is required."
    if len(reference) > MAX_REFERENCE_LENGTH:
        return False, (f"Reference must be {MAX_REFERENCE_LENGTH} "
                       "characters or less")
    if reference and not (reference[:2] in REFERENCE_PREFIX
                          and reference[2:].isdigit()):
        return False, "Reference must look like PO0012 or DN0012."
    for movement in movements:
        if (reference and movement["reference"] == reference
                and movement["product_id"] == product_id):
            return False, (f"Reference {reference} has already been "
                           "recorded for this product.")
    when, error = _check_date(when)
    if error:
        return False, error
    if product["quantity"] + quantity > MAX_STOCK_LEVEL:
        return False, (f"Stock can't go above {MAX_STOCK_LEVEL} "
                       "units.")

    product["quantity"] += quantity
    movement = _make_movement(movements, product, "incoming", quantity,
                              reference, "", user, when)
    return True, movement
