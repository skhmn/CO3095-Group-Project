"""Supplier reports module, SUP8 and SUP9."""


def supplier_performance_report(suppliers: list, orders: list,
                                supplier_id: str) -> dict:
    """SUP8, Generate a performance report for a supplier.

    Returns a dict with the supplier's delivery statistics.
    """
    pass


def purchase_spending_report(orders: list, start_date: str, end_date: str,
                             group_by: str) -> dict:
    """SUP9, Generate a purchase spending report for a date range.

    Returns a dict with the total spent, grouped by supplier or month.
    """
    pass
