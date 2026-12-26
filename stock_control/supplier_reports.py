"""Supplier reports module, SUP8 and SUP9."""

from datetime import date, timedelta


def supplier_performance_report(suppliers: list, orders: list,
                                supplier_id: str) -> tuple:
    """SUP8, Generate a performance report for a supplier.
    Returns (True, report) or (False, error).
    """
    supplier = None
    for item in suppliers:
        if item["supplier_id"] == supplier_id:
            supplier = item
    if supplier is None:
        return False, "Supplier not found"
    total = 0
    received = 0
    on_time = 0
    late = 0
    partial = 0
    cancelled = 0
    for order in orders:
        if order["supplier_id"] != supplier_id:
            continue
        total = total + 1
        if order["status"] == "CANCELLED":
            cancelled = cancelled + 1
        elif order["status"] == "PARTIAL":
            partial = partial + 1
        elif order["status"] == "RECEIVED":
            received = received + 1
            created = date.fromisoformat(order["created"])
            limit = created + timedelta(days=supplier["lead_time_days"])
            if date.fromisoformat(order["received_date"]) <= limit:
                on_time = on_time + 1
            else:
                late = late + 1
    if received == 0:
        on_time_rate = 0
        rating = "NO DATA"
    else:
        on_time_rate = round(on_time / received * 100, 1)
        if on_time_rate >= 80:
            rating = "GOOD"
        elif on_time_rate >= 50:
            rating = "AVERAGE"
        else:
            rating = "POOR"
    report = {
        "supplier_id": supplier_id,
        "name": supplier["name"],
        "total_orders": total,
        "received": received,
        "on_time": on_time,
        "late": late,
        "partial": partial,
        "cancelled": cancelled,
        "on_time_rate": on_time_rate,
        "rating": rating
    }
    return True, report


def purchase_spending_report(orders: list, start_date: str, end_date: str,
                             group_by: str) -> dict:
    """SUP9, Generate a purchase spending report for a date range.

    Returns a dict with the total spent, grouped by supplier or month.
    """
    pass
