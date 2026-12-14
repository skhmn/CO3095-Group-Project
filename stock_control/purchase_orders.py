"""Purchase orders module, SUP4 to SUP7."""


def load_purchase_orders(file_path: str) -> list:
    """Load all purchase orders from the text file."""
    pass


def save_purchase_orders(orders: list, file_path: str) -> None:
    """Save all purchase orders to the text file."""
    pass


def create_purchase_order(orders: list, suppliers: list, products: list,
                          supplier_id: str, items: list) -> tuple:
    """SUP4, Create a purchase order.

    Returns (True, order) or (False, error).
    """
    pass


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
