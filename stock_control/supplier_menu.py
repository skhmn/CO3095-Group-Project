"""supplier menu, text interface for SUP1 to SUP9."""

from stock_control.suppliers import (load_suppliers, save_suppliers,
                                     add_supplier, search_suppliers,
                                     edit_supplier, CATEGORIES)

from stock_control.purchase_orders import (load_purchase_orders,
                                           save_purchase_orders,
                                           create_purchase_order,
                                           reorder_suggestions,
                                           approve_or_cancel_order,
                                           receive_delivery,
                                           ORDERS_FILE)

from stock_control.inventory import (load_products, save_products,
                                     PRODUCTS_FILE)

from stock_control.supplier_reports import (supplier_performance_report,
                                            purchase_spending_report)

from stock_control import audit

from stock_control.user_access import permission_check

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
        audit.log_event(
            action="ADD_SUPPLIER",
            product=result['name'],
            details=result['supplier_id'],
            user="",
            before="N/A",
            after=result
        )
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


def edit_supplier_option(suppliers: list) -> None:
    """Ask the user for the changes and edit the supplier."""
    supplier_id = input("Supplier id: ")
    print("Leave empty the fields you don't want to change")
    changes = {}
    name = input("New name: ")
    if name != "":
        changes["name"] = name
    email = input("New email: ")
    if email != "":
        changes["email"] = email
    phone = input("New phone: ")
    if phone != "":
        changes["phone"] = phone
    lead_time = input("New lead time (days): ")
    if lead_time.isdigit():
        changes["lead_time_days"] = int(lead_time)
    active = input("Active? (y/n): ")
    if active == "y":
        changes["active"] = True
    elif active == "n":
        changes["active"] = False

    # save state before update for logs
    before_state = next((dict(s) for s in suppliers if s["supplier_id"] == supplier_id), None)

    ok, result = edit_supplier(suppliers, supplier_id, changes)
    if ok:
        save_suppliers(suppliers, SUPPLIERS_FILE)
        print("Supplier updated:", result["supplier_id"])
        audit.log_event(
            action="EDIT_SUPPLIER",
            product=result['name'],
            details=result['supplier_id'],
            user="",
            before=before_state,
            after=result
        )
    else:
        print("Error:", result)


def create_order_option(suppliers: list) -> None:
    """Ask the user for the order details and create it."""
    orders = load_purchase_orders(ORDERS_FILE)
    products = load_products(PRODUCTS_FILE)
    supplier_id = input("Supplier id: ")
    items = []
    while True:
        product_id = input("Product id (empty to finish): ")
        if product_id == "":
            break
        quantity = input("Quantity: ")
        if not quantity.isdigit():
            print("Quantity must be a number")
            continue
        items.append({"product_id": product_id, "quantity": int(quantity)})
    ok, result = create_purchase_order(orders, suppliers, products,
                                       supplier_id, items)
    if ok:
        save_purchase_orders(orders, ORDERS_FILE)
        print("Order created:", result["order_id"], "total", result["total"])
    else:
        print("Error:", result)


def reorder_option(suppliers: list) -> None:
    """Show the products that need reordering."""
    orders = load_purchase_orders(ORDERS_FILE)
    products = load_products(PRODUCTS_FILE)
    suggestions = reorder_suggestions(products, suppliers, orders)
    if len(suggestions) == 0:
        print("No products need reordering")
    for item in suggestions:
        print(item["urgency"], item["product_id"], item["name"],
              "| stock:", item["quantity"], "| incoming:", item["pending"],
              "| order:", item["suggested"], item["note"])


def approve_or_cancel_option(current_user) -> None:
    """Show the open orders and approve or cancel one."""
    orders = load_purchase_orders(ORDERS_FILE)
    for order in orders:
        if order["status"] == "PENDING" or order["status"] == "APPROVED":
            print(order["order_id"], order["supplier_id"],
                  order["total"], order["status"])
    order_id = input("Order id: ")
    action = input("Action (approve/cancel): ")
    if current_user['role'] in ['admin', 'supervisor']:
        user_role = "manager"
    else:
        user_role = "staff"
    ok, result = approve_or_cancel_order(orders, order_id, action, user_role)
    if ok:
        save_purchase_orders(orders, ORDERS_FILE)
        print("Order", result["order_id"], "is now", result["status"])
    else:
        print("Error:", result)


def receive_delivery_option() -> None:
    """Show the approved orders and record a delivery."""
    orders = load_purchase_orders(ORDERS_FILE)
    products = load_products(PRODUCTS_FILE)
    for order in orders:
        if order["status"] == "APPROVED" or order["status"] == "PARTIAL":
            print(order["order_id"], order["supplier_id"], order["status"])
            for line in order["items"]:
                print("   ", line["product_id"], "ordered:",
                      line["quantity"], "received:", line.get("received", 0))
    order_id = input("Order id: ")
    received_items = {}
    while True:
        product_id = input("Product id (empty to finish): ")
        if product_id == "":
            break
        quantity = input("Quantity received: ")
        if not quantity.isdigit():
            print("Quantity must be a number")
            continue
        received_items[product_id] = int(quantity)
    ok, result = receive_delivery(orders, products, order_id, received_items)
    if ok:
        save_purchase_orders(orders, ORDERS_FILE)
        save_products(products, PRODUCTS_FILE)
        print("Order", result["order_id"], "is now", result["status"])
    else:
        print("Error:", result)


def performance_report_option(suppliers: list) -> None:
    """Show the performance report of a supplier."""
    orders = load_purchase_orders(ORDERS_FILE)
    supplier_id = input("Supplier id: ")
    ok, result = supplier_performance_report(suppliers, orders, supplier_id)
    if not ok:
        print("Error:", result)
        return
    print("\nReport for", result["supplier_id"], result["name"])
    print("Total orders:", result["total_orders"])
    print("Received:", result["received"])
    print("On time:", result["on_time"], "| Late:", result["late"])
    print("Partial:", result["partial"], "| Cancelled:", result["cancelled"])
    print("On time rate:", result["on_time_rate"], "%")
    print("Rating:", result["rating"])


def spending_report_option() -> None:
    """Show the purchase spending between two dates."""
    orders = load_purchase_orders(ORDERS_FILE)
    start_date = input("Start date (YYYY-MM-DD): ")
    end_date = input("End date (YYYY-MM-DD): ")
    group_by = input("Group by (supplier/month): ")
    ok, result = purchase_spending_report(orders, start_date, end_date,
                                          group_by)
    if not ok:
        print("Error:", result)
        return
    print("\nTotal spent:", result["total"])
    for key in result["groups"]:
        print(key, ":", result["groups"][key])
    print("Top spending:", result["top"])


def supplier_menu(current_user) -> None:
    """Show the supplier menu until the user goes back."""
    suppliers = load_suppliers(SUPPLIERS_FILE)
    menu_permisson = {
        "1": "add_supplier",
        "2": "search_suppliers",
        "3": "edit_supplier",
        "4": "create_purchase_order",
        "5": "reorder_suggestions",
        "6": "approve_or_cancel_order",
        "7": "receive_delivery",
        "8": "supplier_performance_report",
        "9": "purchase_spending_report",
    }
    while True:
        print("\n--- Suppliers ---")
        print("1. Add a supplier")
        print("2. Search suppliers")
        print("3. Edit or deactivate a supplier")
        print("4. Create a purchase order")
        print("5. Reorder suggestions")
        print("6. Approve or cancel an order")
        print("7. Receive a delivery")
        print("8. Supplier performance report")
        print("9. Purchase spending report")
        print("0. Back")
        option = input("Choose an option: ")

        if option in menu_permisson:
            action = menu_permisson[option]

            if not permission_check(current_user, action):
                print("Access denied")
                continue

        if option == "1":
            add_supplier_option(suppliers)
        elif option == "2":
            search_suppliers_option(suppliers)
        elif option == "3":
            edit_supplier_option(suppliers)
        elif option == "4":
            create_order_option(suppliers)
        elif option == "5":
            reorder_option(suppliers)
        elif option == "6":
            approve_or_cancel_option(current_user)
        elif option == "7":
            receive_delivery_option()
        elif option == "8":
            performance_report_option(suppliers)
        elif option == "9":
            spending_report_option()
        elif option == "0":
            break
        else:
            print("Invalid option")
