"""stock movements module, STK4-6 and STK9
every change to a products stock level is saved as a movement
stored in JSON text file, data/movements.json
each movement is a dict
STK9 also here as a stock take is also a movement
"""

import json
import os
from datetime import date

from stock_control.inventory import is_low_stock


MOVEMENTS_FILE = "data/movements.json"

MAX_MOVEMENT_QUANTITY = 100000  # largest amount allowed in one movement
MAX_STOCK_LEVEL = 1000000  # largest stock a product can hold
MAX_REFERENCE_LENGTH = 20
MAX_NOTE_LENGTH = 200
REFERENCE_PREFIX = ("PO", "DN")  # purchase order, delivery note
OUTGOING_REASONS = ("sale", "damaged", "expired", "other")
ALERT_LEVELS = ("all", "out", "critical", "low")
SEVERITY_ORDER = {"out": 0, "critical": 1, "low": 2}


# file i/o

def load_movements(file_path: str) -> list:
    """load all movement from text file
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
    """build movement, add to list and return it"""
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


# stk5


def record_outgoing(products: list, movements: list, product_id: str,
                    quantity: int, reason: str, user: str, note: str = "",
                    when: str = "") -> tuple:
    """STK5 record stock leaving or written off as damaged
    product must exist and not be removed
    quantity must be a whole number 1-MAX_MOVEMENT_QUANTITY
    and no more than stock on hand so it never goes below 0
    reason must be one of OUTGOING_REASONS
    a note is required when reason is damaged, expired or other
    and can at most be MAX_NOTE_LENGTH characters
    user who recorded it is required
    when is date, empty means today and cant be in future
    movement type = outgoing for a sale, otherwise its the reason

    Returns (True, movement) or (False, error). on error nothing changes
    after, menu can call is_low_stock to warn user
    if product has dropped to reorder level
    """
    user = (user or "").strip()
    reason = (reason or "").strip().lower()
    note = (note or "").strip()

    product = _find_active_product(products, product_id)
    if product is None:
        return False, f"No product with ID '{product_id}'."
    quantity, error = _check_movement_quantity(quantity)
    if error:
        return False, error
    if reason not in OUTGOING_REASONS:
        return False, ("Reason must be one of: "
                       f"{', '.join(OUTGOING_REASONS)}.")
    if reason != "sale" and not note:
        return False, f"A note is required when the reason is {reason}."
    if len(note) > MAX_NOTE_LENGTH:
        return False, (f"Note must be {MAX_NOTE_LENGTH} characters "
                       "or less.")
    if not user:
        return False, "The user recording the stock is required."
    when, error = _check_date(when)
    if error:
        return False, error
    if quantity > product["quantity"]:
        return False, (f"Not enough stock: only {product['quantity']}"
                       " available.")

    if reason == "sale":
        kind = "outgoing"
    else:
        kind = reason
    product["quantity"] -= quantity
    movement = _make_movement(movements, product, kind, quantity, "",
                              note, user, when)
    return True, movement


# STK6

def get_low_stock_alerts(products: list, category: str = "",
                         supplier_id: str = "",
                         level: str = "all") -> tuple:
    """STK6 list products at or below reorder level
    each alert has a severity:
    "out" quantity is 0
    "critical" quantity is at or below half reorder level
    "low" quantity is at or below reorder level
    category and supplier_id, if given, filter alerts (case-insensitive)
    level is "all" or one severity, to show only that severity
    removed products never raise alerts
    suggested_order is how many to order to get back to twice the
    reorder level(at least 1)
    alerts sorted most urgent first, then by name.

    Returns (True, list of alerts) or (False, error)
    """
    category = (category or "").strip().lower()
    supplier_id = (supplier_id or "").strip().upper()
    level = (level or "").strip().lower()

    if level not in ALERT_LEVELS:
        return False, f"Level must be one of: {', '.join(ALERT_LEVELS)}."

    alerts = []
    for product in products:
        if not product["active"]:
            continue
        if category and product["category"].lower() != category:
            continue
        if supplier_id and product["supplier_id"].upper() != supplier_id:
            continue
        if not is_low_stock(product):
            continue

        if product["quantity"] == 0:
            severity = "out"
        elif product["quantity"] <= product["reorder_level"] // 2:
            severity = "critical"
        else:
            severity = "low"
        if level != "all" and severity != level:
            continue

        alerts.append({
            "product_id": product["product_id"],
            "name": product["name"],
            "quantity": product["quantity"],
            "reorder_level": product["reorder_level"],
            "severity": severity,
            "suggested_order": max(
                product["reorder_level"] * 2 - product["quantity"], 1),
        })

    alerts.sort(key=lambda a: (SEVERITY_ORDER[a["severity"]],
                               a["name"].lower()))
    return True, alerts

# stk9


def record_stock_take(products: list, movements: list, counts: dict,
                      user: str, reason: str, when: str = "") -> tuple:
    """STK9, record physical stock count and adjust stock to match it

    counts is a dict of product_id -> counted quantity,{"P001":118,"P002:5},
    can't be empty
    every product must exist and not be removed, and every count must be a
    whole number from 0 to MAX_STOCK_LEVEL
    user who did the count and reason required, reason has to be
    MAX_NOTE_LENGTH characters or less
    when is date (YYYY-MM-DD), empty means today, not in future

    all counts checked first, if any invalid, nothing changes.
    products whose count matches system gets no movement. others
    get an adjustment movement of which quantity is the difference
    (negative if stock is missing).

    Returns (True, summary) or (False, error) where summary is a list of
    {"product_id","name", "system", "counted", "difference"} for every
    product counted
    """
    user = (user or "").strip()
    reason = (reason or "").strip()

    if not counts:
        return False, "At least one product count required."
    if not user:
        return False, "The user doing the stock take is required."
    if not reason:
        return False, "Reason for stock take required."
    if len(reason) > MAX_NOTE_LENGTH:
        return False, (f"Reason must be {MAX_NOTE_LENGTH} characters "
                       "or less.")
    when, error = _check_date(when)
    if error:
        return False, error

    checked = []
    for product_id, counted in counts.items():
        product = _find_active_product(products, product_id)
        if product is None:
            return False, f"No product with ID '{product_id}'."
        if (isinstance(counted, bool) or not isinstance(counted, int)
                or not 0 <= counted <= MAX_STOCK_LEVEL):
            return False, (f"Count for {product_id} must be a whole number "
                           f"from 0 to {MAX_STOCK_LEVEL}.")
        checked.append((product, counted))

    summary = []
    for product, counted in checked:
        difference = counted - product["quantity"]
        summary.append({
            "product_id": product["product_id"],
            "name": product["name"],
            "system": product["quantity"],
            "counted": counted,
            "difference": difference,
        })
        if difference == 0:
            continue
        product["quantity"] = counted
        _make_movement(movements, product, "adjustment", difference, "",
                       reason, user, when)
    return True, summary
