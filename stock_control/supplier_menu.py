"""supplier menu, text interface for SUP1 to SUP3."""

from stock_control.suppliers import (load_suppliers, save_suppliers,
                                     add_supplier, search_suppliers,
                                     CATEGORIES)

SUPPLIERS_FILE = "data/suppliers.json"


def add_supplier_option(suppliers: list) -> None:
    """Ask the user for the supplier details and add it."""
    name = input("Name: ")
    email = input("Email: ")
    phone = input("Phone: ")
    print("Categories:", ", ".join(CATEGORIES))
    category = input("Category: ")
    lead_time = input("Lead time (days): ")
    if not lead_time.isdigit():
        print("Lead time must be a number")
        return
    ok, result = add_supplier(suppliers, name, email, phone, category,
                              int(lead_time))
    if ok:
        save_suppliers(suppliers, SUPPLIERS_FILE)
        print("Supplier added with id", result["supplier_id"])
    else:
        print("Error:", result)


def search_suppliers_option(suppliers: list) -> None:
    """Ask the user for the filters and show the suppliers found."""
    keyword = input("Keyword (empty for all): ")
    category = input("Category (empty for all): ")
    inactive = input("Include inactive? (y/n): ")
    results = search_suppliers(suppliers, keyword, category,
                               inactive == "y")
    if len(results) == 0:
        print("No suppliers found")
    for supplier in results:
        print(supplier["supplier_id"], supplier["name"],
              supplier["email"], supplier["category"])


def supplier_menu() -> None:
    """Show the supplier menu until the user goes back."""
    suppliers = load_suppliers(SUPPLIERS_FILE)
    while True:
        print("\n--- Suppliers ---")
        print("1. Add a supplier")
        print("2. Search suppliers")
        print("0. Back")
        option = input("Choose an option: ")
        if option == "1":
            add_supplier_option(suppliers)
        elif option == "2":
            search_suppliers_option(suppliers)
        elif option == "0":
            break
        else:
            print("Invalid option")
