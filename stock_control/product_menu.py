"""product and stock menu, text interface for STK1-9"""

from stock_control.inventory import (load_products, save_products,
                                     add_product, search_stock,
                                     edit_product, remove_product,
                                     is_low_stock, PRODUCTS_FILE,
                                     SORT_OPTIONS)
from stock_control.stock_movements import (load_movements, save_movements,
                                           record_incoming, record_outgoing,
                                           get_low_stock_alerts,
                                           record_stock_take,
                                           MOVEMENTS_FILE, OUTGOING_REASONS,
                                           ALERT_LEVELS)
from stock_control.stock_reports import (get_movement_history,
                                         stock_valuation_report,
                                         MOVEMENT_TYPES, GROUP_OPTIONS)


def print_product(product: dict) -> None:
    """print one product on a single line"""
    warning = " LOW STOCK" if is_low_stock(product) else ""
    print(product["product_id"], product["name"], product["category"],
          "| price:", f"{product['unit_price']:.2f}",
          "| stock:", product["quantity"],
          "| reorder at:", product["reorder_level"],
          "| supplier:", product["supplier_id"] or "-", warning)


def add_product_option(products: list) -> None:
    """STK1 ask for product details and add it"""
    name = input("Name: ")
    category = input("Category: ")
    price = input("Unit price: ")
    quantity = input("Starting quantity: ")
    reorder_level = input("Reorder level: ")
    supplier_id = input("Supplier id(e.g. S001, empty for none): ")
    ok, result = add_product(products, name, category, price, quantity,
                             reorder_level, supplier_id)
    if ok:
        save_products(products, PRODUCTS_FILE)
        print("Product added with id", result["product_id"])
    else:
        print("Error:", result)


def search_stock_option(products: list) -> None:
    """STK2 ask for filters and show product found"""
    keyword = input("Keyword (name or id, empty for all): ")
    category = input("Category (empty for all): ")
    low_only = input("Low stock only? (y/n): ")
    sort_by = input(f"Sort by ({'/'.join(SORT_OPTIONS)}, empty for name): ")
    ok, result = search_stock(products, keyword, category, low_only == "y",
                              sort_by or "name")
    if not ok:
        print("Error:", result)
        return
    if len(result) == 0:
        print("No products found")
    for product in result:
        print_product(product)


def edit_product_option(products: list) -> None:
    """STK3 ask for changes and edit product"""
    product_id = input("Product id: ")
    print("Leave empty fields that you don't want to change.")
    changes = {}
    for field, prompt in (("name", "New name: "),
                          ("category", "New category: "),
                          ("unit_price", "New unit price: "),
                          ("reorder_level", "New reorder level: "),
                          ("supplier_id", "New supplier id: ")):
        value = input(prompt)
        if value != "":
            changes[field] = value
    ok, result = edit_product(products, product_id, changes)
    if ok:
        save_products(products, PRODUCTS_FILE)
        print("Product updated: ", result["product_id"])
    else:
        print("Error:", result)


def remove_product_option(products: list) -> None:
    """STK3 ask for product and remove it after confirming"""
    product_id = input("Product id: ")
    sure = input(f"Remove {product_id}? its history is kept. (y/n): ")
    if sure != "y":
        print("Cancelled")
        return
    ok, result = remove_product(products, product_id)
    if ok:
        save_products(products, PRODUCTS_FILE)
        print("Product removed:", result["product_id"])
    else:
        print("Error:", result)


def incoming_option(products: list, movements: list) -> None:
    """STK4 record stock arriving"""
    product_id = input("Product id: ")
    quantity = input("Quantity received: ")
    reference = input("Reference (e.g. PO0012 or DN0034, empty for none): ")
    user = input("Recorded by: ")
    when = input("Date(YYYY-MM-DD, empty for today): ")
    ok, result = record_incoming(products, movements, product_id, quantity,
                                 user, reference, when)
    if ok:
        save_products(products, PRODUCTS_FILE)
        save_movements(movements, MOVEMENTS_FILE)
        print("Recorded", result["movement_id"], "- stock is now",
              result["stock_after"])
    else:
        print("Error:", result)


def outgoing_option(products: list, movements: list) -> None:
    """STK5 record stock leaving or damaged"""
    product_id = input("Product id: ")
    quantity = input("Quantity: ")
    reason = input(f"Reason ({'/'.join(OUTGOING_REASONS)}): ")
    note = input("Note (required unless reason is sale): ")
    user = input("Recorded by: ")
    when = input("Date (YYYY-MM-DD, empty for today): ")
    ok, result = record_outgoing(products, movements, product_id, quantity,
                                 reason, user, note, when)
    if not ok:
        print("Error:", result)
        return
    save_products(products, PRODUCTS_FILE)
    save_movements(movements, MOVEMENTS_FILE)
    print("Recorded", result["movement_id"], "-stock is now",
          result["stock_after"])
    for product in products:
        if product["product_id"] == result["product_id"] \
                and is_low_stock(product):
            print("Warning: this product is now at or below its "
                  "reorder level")


def low_stock_option(products: list) -> None:
    """STK6 show low stock alerts"""
    category = input("Category (empty for all): ")
    supplier_id = input("Supplier id (empty fpr all): ")
    level = input(f"Level ({'/'.join(ALERT_LEVELS)}, empty for all): ")
    ok, result = get_low_stock_alerts(products, category, supplier_id,
                                      level or "all")
    if not ok:
        print("Error: ", result)
        return
    if len(result) == 0:
        print("No low stock alerts")
    for alert in result:
        print(alert["severity"].upper(), alert["product_id"], alert["name"],
              "| stock:", alert["quantity"],
              "| reorder at:", alert["reorder_level"],
              "| suggested order:", alert["suggested_order"])


def history_option(products: list, movements: list) -> None:
    """STK7 show movement history"""
    product_id = input("Product id (empty for all): ")
    movement_type = input(f"Type ({'/'.join(MOVEMENT_TYPES)},"
                          "empty for all): ")
    start_date = input("From date (YYYY-MM-DD, empty for any): ")
    end_date = input("To date(YYYY-MM-DD, empty for any): ")
    oldest = input("Oldest first? (y/n): ")
    ok, result = get_movement_history(products, movements, product_id,
                                      movement_type, start_date, end_date,
                                      oldest != "y")
    if not ok:
        print("Error: ", result)
        return
    if len(result) == 0:
        print("No movements found")
    for entry in result:
        print(entry["date"], entry["movement_id"], entry["product_id"],
              entry["product_name"], "|", entry["type"],
              "| qty:", entry["quantity"], "| stock after:",
              entry["stock_after"], "| by:", entry["user"],
              entry["reference"], entry["note"])


def valuation_option(products: list) -> None:
    """STK8 show stock valuation report"""
    group_by = input(f"Group by ({'/'.join(GROUP_OPTIONS)},"
                     "empty for product): ")
    category = input("Category (empty for all): ")
    hide_zero = input("Hide products with no stock? (y/n): ")
    ok, result = stock_valuation_report(products, category,
                                        group_by or "product",
                                        hide_zero != "y")
    if not ok:
        print("Error:", result)
        return
    print("\n---Stock valuation report,", result["generated"], "---")
    for row in result["rows"]:
        print(row["name"], "| products:", row["products"],
              "| units:", row["units"], "| value:", f"{row['value']:.2f}")
    print("Total units:", result["total_units"],
          "| Total value:", f"{result['total_value']:.2f}")


def stock_take_option(products: list, movements: list) -> None:
    """STK9 enter counted quantities and adjust stock"""
    counts = {}
    while True:
        product_id = input("Product id (empty to finish): ")
        if product_id == "":
            break
        counted = input("Counted quantity: ")
        if not counted.isdigit():
            print("Count must be a whole number")
            continue
        counts[product_id] = int(counted)
    user = input("Counted by: ")
    reason = input("Reason (eg monthly stock take etc): ")
    when = input("Date (YYYY-MM-DD, empty for today): ")
    ok, result = record_stock_take(products, movements, counts, user,
                                   reason, when)
    if not ok:
        print("Error:", result)
        return
    save_products(products, PRODUCTS_FILE)
    save_movements(movements, MOVEMENTS_FILE)
    for line in result:
        print(line["product_id"], line["name"], "| system:", line["system"],
              "| counted:", line["counted"],
              "| difference:", line["difference"])


def product_menu() -> None:
    """show product and stock menu until user goes back"""
    products = load_products(PRODUCTS_FILE)
    movements = load_movements(MOVEMENTS_FILE)
    while True:
        print("\n--- Products and stock---")
        print("1. Add a product")
        print("2. Search stock levels")
        print("3. Edit a product")
        print("4. Remove a product")
        print("5. Record incoming stock")
        print("6. Record outgoing or damaged stock")
        print("7. Low stock alerts")
        print("8. Movement history")
        print("9. Stock valuation report")
        print("10. Stock take/adjustment")
        print("0. Back")
        option = input("Choose and option: ")
        if option == "1":
            add_product_option(products)
        elif option == "2":
            search_stock_option(products)
        elif option == "3":
            edit_product_option(products)
        elif option == "4":
            remove_product_option(products)
        elif option == "5":
            incoming_option(products, movements)
        elif option == "6":
            outgoing_option(products, movements)
        elif option == "7":
            low_stock_option(products)
        elif option == "8":
            history_option(products, movements)
        elif option == "9":
            valuation_option(products)
        elif option == "10":
            stock_take_option(products, movements)
        elif option == "0":
            break
        else:
            print("Invalid option")
