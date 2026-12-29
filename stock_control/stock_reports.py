"""stock reports module, STK7, STK8
read products and movements without changing them
dates are YYYY-MM-DD, same as in movements.json
"""

from datetime import date

MOVEMENT_TYPES = ("incoming", "outgoing", "damaged", "expired", "adjustment")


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
    movement_type = (movement_type or "").strip()

    names = {p["product_id"]: p["name"] for p in products}
    if product_id and product_id not in names:
        return False, f"No product with ID '{product_id}'."
    if movement_type and movement_type not in MOVEMENT_TYPES:
        return False, ("Movement type must be one of: "
                       f"{','.join(MOVEMENT_TYPES)}.")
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
