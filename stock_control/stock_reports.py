"""stock reports module, STK7, STK8
read products and movements without changing them
dates are YYYY-MM-DD, same as in movements.json
"""

from datetime import date
MOVEMENT_TYPES = ("incoming", "outgoing", "damaged", "expired", "other",
                  "adjustment")
GROUP_OPTIONS = ("product", "category", "supplier")

# helpers


def _parse_optional_date(value, label: str):
    """ return (date text, None) for valid YYYY-MM-DD date
    ("", None) if no date given, otherwise (None,error).
    """
    if not value:
        return "", None
    try:
        return date.fromisoformat(value).isoformat(), None
    except (TypeError, ValueError):
        return None, f"{label} must be in the format YYYY-MM-DD."

# stk7


def get_movement_history(products: list, movements: list,
                         product_id: str = "", movement_type: str = "",
                         start_date: str = "", end_date: str = "",
                         newest_first: bool = True) -> tuple:
    """STK7, show history of stock movements
    product_id if give must be an existing product ( removed products
    allowed, so history can still be seen)
    movement_type if given must be one of MOVEMENT_TYPES
    start_date and end_date if given are YYYY-MM-DD and include that day,
    start_date cannot be after end_date
    newest_first sorts by date (then movement ID) newest or oldest first

    each entry is a copy of the movement with product name added
    Returns (True, list of entries) or (False, error)
    """
    product_id = (product_id or "").strip()
    movement_type = (movement_type or "").strip().lower()

    names = {p["product_id"]: p["name"] for p in products}
    if product_id and product_id not in names:
        return False, f"No product with ID '{product_id}'."
    if movement_type and movement_type not in MOVEMENT_TYPES:
        return False, ("Movement type must be one of: "
                       f"{', '.join(MOVEMENT_TYPES)}.")
    start, error = _parse_optional_date(start_date, "Start date")
    if error:
        return False, error
    end, error = _parse_optional_date(end_date, "End date")
    if error:
        return False, error
    if start and end and start > end:
        return False, "Start date can't be after end date."

    history = []
    for movement in movements:
        if product_id and movement["product_id"] != product_id:
            continue
        if movement_type and movement["type"] != movement_type:
            continue
        if start and movement["date"] < start:
            continue
        if end and movement["date"] > end:
            continue
        entry = dict(movement)
        entry["product_name"] = names.get(movement["product_id"], "Unknown")
        history.append(entry)

    history.sort(key=lambda m: (m["date"], m["movement_id"]),
                 reverse=newest_first)
    return True, history

# stk8


def stock_valuation_report(products: list, category: str = "",
                           group_by: str = "product",
                           include_zero_stock: bool = True) -> tuple:
    """STK8, report value of stock on hand (quantity x unit price)

    category, if given, only keeps that category (case-insensitive)
    group_by is "product" (one row per product), "category" or
    "supplier" (one row per group with products added together)
    include_zero_stock False leaves out products with no stock
    removed products never included
    rows sorted by value, highest first then by name

    returns (True, report) or (False, error) where report is
    {"rows": [...], "total_units": n, "total_value": x,
    "generated": "YYYY-MM-DD"}.
    """
    category = (category or "").strip().lower()
    group_by = (group_by or "").strip().lower()

    if group_by not in GROUP_OPTIONS:
        return False, f"group_by must be one of: {', '.join(GROUP_OPTIONS)}."

    groups = {}
    for product in products:
        if not product["active"]:
            continue
        if category and product["category"].lower() != category:
            continue
        if not include_zero_stock and product["quantity"] == 0:
            continue

        if group_by == "product":
            key = f"{product['product_id']} {product['name']}"
        elif group_by == "category":
            key = product["category"]
        elif product["supplier_id"]:
            key = product["supplier_id"]
        else:
            key = "No supplier"

        if key not in groups:
            groups[key] = {"name": key, "products": 0, "units": 0,
                           "value": 0.0}

        groups[key]["products"] += 1
        groups[key]["units"] += product["quantity"]
        groups[key]["value"] += product["quantity"] * product["unit_price"]

    rows = list(groups.values())
    for row in rows:
        row["value"] = round(row["value"], 2)
    rows.sort(key=lambda r: (-r["value"], r["name"].lower()))

    report = {
        "rows": rows,
        "total_units": sum(r["units"] for r in rows),
        "total_value": round(sum(r["value"] for r in rows), 2),
        "generated": date.today().isoformat(),
    }
    return True, report
