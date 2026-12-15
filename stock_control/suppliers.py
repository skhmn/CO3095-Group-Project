"""Suppliers module, SUP1 to SUP3 Oscar."""

import json
import os

CATEGORIES = ["electronics", "food", "clothing", "furniture", "other"]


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
    if name.strip() == "":
        return False, "Name cannot be empty"
    if len(name) > 50:
        return False, "Name is too long (max 50 characters)"
    for supplier in suppliers:
        if supplier["name"].lower() == name.lower():
            return False, "A supplier with this name already exists"
    if "@" not in email or "." not in email:
        return False, "Invalid email"
    if not phone.isdigit():
        return False, "Phone must contain only digits"
    if len(phone) != 11:
        return False, "Phone must have 11 digits"
    if category not in CATEGORIES:
        return False, "Invalid category"
    if lead_time_days < 1 or lead_time_days > 60:
        return False, "Lead time must be between 1 and 60 days"
    supplier_id = "S" + str(len(suppliers) + 1).zfill(3)
    new_supplier = {
        "supplier_id": supplier_id,
        "name": name.strip(),
        "email": email,
        "phone": phone,
        "category": category,
        "lead_time_days": lead_time_days,
        "active": True
    }
    suppliers.append(new_supplier)
    return True, new_supplier


def search_suppliers(suppliers: list, keyword: str, category: str,
                     include_inactive: bool) -> list:
    """SUP2, Search suppliers by keyword and filters"""
    results = []
    keyword = keyword.strip().lower()
    for supplier in suppliers:
        if not supplier["active"] and not include_inactive:
            continue
        if category != "":
            if supplier["category"] != category:
                continue
        if keyword == "":
            results.append(supplier)
        elif keyword in supplier["name"].lower():
            results.append(supplier)
        elif keyword in supplier["email"].lower():
            results.append(supplier)
        elif keyword in supplier["phone"]:
            results.append(supplier)
        elif keyword == supplier["supplier_id"].lower():
            results.append(supplier)
    return results


def edit_supplier(suppliers: list, supplier_id: str, changes: dict) -> tuple:
    """SUP3, Edit or deactivate a supplier"""
    supplier = None
    for item in suppliers:
        if item["supplier_id"] == supplier_id:
            supplier = item
    if supplier is None:
        return False, "Supplier not found"
    if len(changes) == 0:
        return False, "No changes to save"
    if "name" in changes:
        if changes["name"].strip() == "":
            return False, "Name cannot be empty"
    if "email" in changes:
        if "@" not in changes["email"] or "." not in changes["email"]:
            return False, "Invalid email"
    if "phone" in changes:
        if not changes["phone"].isdigit() or len(changes["phone"]) != 11:
            return False, "Phone must have 11 digits"
    if "lead_time_days" in changes:
        if changes["lead_time_days"] < 1 or changes["lead_time_days"] > 60:
            return False, "Lead time must be between 1 and 60 days"
    supplier.update(changes)
    return True, supplier
