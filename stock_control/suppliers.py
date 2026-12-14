"""Suppliers module, SUP1 to SUP3 Oscar."""

import json
import os


def load_suppliers(file_path: str) -> list:
    """Load all suppliers from the text file."""
    if not os.path.exists(file_path):
        return []
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            suppliers = json.load(file)
    except (json.JSONDecodeError, OSError):
        return []
    if not isinstance(suppliers, list):
        return []
    return suppliers


def save_suppliers(suppliers: list, file_path: str) -> None:
    """Save all suppliers to the text file."""
    folder = os.path.dirname(file_path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(suppliers, file, indent=4)


def add_supplier(suppliers: list, name: str, email: str, phone: str,
                 category: str, lead_time_days: int) -> tuple:
    """SUP1, Add a supplier. Returns (True, supplier) or (False, error)."""
    pass


def search_suppliers(suppliers: list, keyword: str, category: str,
                     include_inactive: bool) -> list:
    """SUP2, Search suppliers by keyword and filters."""
    pass


def edit_supplier(suppliers: list, supplier_id: str, changes: dict) -> tuple:
    """SUP3, Edit or deactivate a supplier."""
    pass
