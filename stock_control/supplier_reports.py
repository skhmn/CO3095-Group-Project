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
                             group_by: str) -> tuple:
    """SUP9, Generate a purchase spending report for a date range.
    Returns (True, report) or (False, error).
    """

    if group_by != "supplier" and group_by != "month":
        return False, "Group by must be supplier or month"
    try:
        start = date.fromisoformat(start_date)
        end = date.fromisoformat(end_date)
    except ValueError:
        return False, "Dates must be YYYY-MM-DD"
    if start > end:
        return False, "Start date must be before end date"
    groups = {}
    total = 0
    for order in orders:
        if order["status"] == "PENDING" or order["status"] == "CANCELLED":
            continue
        created = date.fromisoformat(order["created"])
        if created < start or created > end:
            continue
        if group_by == "supplier":
            key = order["supplier_id"]
        else:
            key = order["created"][:7]
        if key not in groups:
            groups[key] = 0
        groups[key] = round(groups[key] + order["total"], 2)
        total = round(total + order["total"], 2)
    if len(groups) == 0:
        return False, "No spending in this period"
    top = ""
    top_amount = 0
    for key in groups:
        if groups[key] > top_amount:
            top = key
            top_amount = groups[key]
    report = {
        "total": total,
        "groups": groups,
        "top": top
    }
    return True, report
