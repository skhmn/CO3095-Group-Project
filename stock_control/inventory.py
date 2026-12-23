"""STk 1 to STK3: add search, edit or remove products
 each product is a dictionary, stored in  JSON text file, data/products.json
"""
import json
import os
from stock_control import audit

PRODUCTS_FILE = "data/products.json"

MAX_NAME_LENGTH = 50
MAX_CATEGORY_LENGTH = 30
SORT_OPTIONS = ("name", "quantity", "price")
FIELDS = ["product_id", "name", "category", "unit_price", "quantity",
          "reorder_level", "supplier_id", "active"]
# Fields that edit_product is allowed to change.
# Quantity is left out on purpose
# stock levels should only change through stock movements
EDITABLE_FIELDS = ["name", "category", "unit_price", "reorder_level",
                   "supplier_id"]


# file I/O


def load_products(file_path: str) -> list:
    """loads all products from text file,
    if file doesn't exist yet returns an empty list"""
    if not os.path.exists(file_path):
        return []
    with open(file_path, encoding="utf-8") as f:
        return json.load(f)


def save_products(products: list, file_path: str) -> None:
    """saves all products into text file"""
    folder = os.path.dirname(file_path)
    if folder:
        os.makedirs(folder, exist_ok=True)

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump([{field: p[field] for field in FIELDS} for p in products],
                  f, indent=4)


# helpers


def _find_product(products: list, product_id: str):
    """returns product with this ID or None"""
    for product in products:
        if product["product_id"] == product_id:
            return product
    return None


def _next_product_id(products: list) -> str:
    """returns next free ID"""
    highest = 0
    for product in products:
        number = product["product_id"][1:]
        if number.isdigit():
            highest = max(highest, int(number))
    return f"P{highest + 1:03d}"


def _name_taken(products: list, name: str, ignore_id: str = "") -> bool:
    """if an active has this name returns true, not case-sensitive"""
    for product in products:
        if (product["active"]
                and product["product_id"] != ignore_id
                and product["name"].lower() == name.lower()):
            return True
    return False


def _check_price(value):
    """returns (price, None) if valid and (None, error) if not"""
    if isinstance(value, bool):
        return None, "Unit price must be a number."
    try:
        price = float(value)
    except (TypeError, ValueError):
        return None, "Unit price must be a number. "
    if price < 0:
        return None, "Unit price can't be negative."
    return round(price, 2), None


def _check_whole_number(value, label: str):
    """returns (number,None) if its a whole number>=0,
     otherwise (None,error)"""
    if isinstance(value, bool):
        return None, f"{label} must be a whole number."
    try:
        number = int(value)
    except(TypeError, ValueError):
        return None, f"{label} must be a whole number"
    if number != float(value):
        return None, f"{label} must be a whole number"
    if number < 0:
        return None, f"{label} can't be negative"
    return number, None


# stk1


def add_product(products: list, name: str, category: str, unit_price: float,
                quantity: int, reorder_level: int,
                supplier_id: str = "") -> tuple:
    """STK1: add a product. returns (True,product) or (False, error)"""
    name = (name or "").strip()
    category = (category or "").strip()
    supplier_id = (supplier_id or "").strip()

    if not name:
        return False, "Product name required."
    if len(name) > MAX_NAME_LENGTH:
        return False, f"Product name must be {MAX_NAME_LENGTH} " \
                      f"characters or less."
    if not category:
        return False, "category is required."
    if len(category) > MAX_CATEGORY_LENGTH:
        return False, f"Category must be {MAX_CATEGORY_LENGTH} " \
                      f"characters or less."
    if supplier_id and not (
            supplier_id[0] == "S" and supplier_id[1:].isdigit()):
        return False, "Supplier ID must look like S001"
    if _name_taken(products, name):
        return False, f"A product called '{name}' already exists."

    price, error = _check_price(unit_price)
    if error:
        return False, error
    quantity, error = _check_whole_number(quantity, "Quantity")
    if error:
        return False, error
    reorder_level, error = _check_whole_number(reorder_level, "Reorder level")
    if error:
        return False, error

    product = {
        "product_id": _next_product_id(products),
        "name": name,
        "category": category,
        "unit_price": price,
        "quantity": quantity,
        "reorder_level": reorder_level,
        "supplier_id": supplier_id,
        "active": True
    }
    products.append(product)
    audit.log_event(
        action="PRODUCT_CREATED",
        product=product["name"],
        details = f"Product ID: {product['product_id']}",
        user = "",
        before = "N/A",
        after = str(product)
    )
    return True, product


# stk2


def is_low_stock(product: dict) -> bool:
    """true if product is at or below reorder level"""
    return product["quantity"] <= product["reorder_level"]


def search_stock(products: list, keyword: str = "", category: str = "",
                 low_stock_only: bool = False,
                 sort_by: str = "name") -> tuple:
    """STK2 search products and current stock levels.
    keyword matches part of name or product id, an empty keyword matches
    everything
    category must match exactly if given
    low_stock_only keeps only products below or at reorder level
    sort_by is name quantity or price
    removed products are not returned
    returns (True, list of matching products) or (False, error)
    """
    keyword = (keyword or "").strip().lower()
    category = (category or "").strip().lower()

    if sort_by not in SORT_OPTIONS:
        return False, f"sort_by must be one the : {','.join(SORT_OPTIONS)}."
    if len(keyword) > MAX_NAME_LENGTH:
        return False, f"Search keywords must be {MAX_NAME_LENGTH} " \
                      f"characters or less."

    results = []
    for product in products:
        if not product["active"]:
            continue
        if keyword and keyword not in product["name"].lower() \
                and keyword not in product["product_id"].lower():
            continue
        if category and product["category"].lower() != category:
            continue
        if low_stock_only and not is_low_stock(product):
            continue
        results.append(product)

    if sort_by == "quantity":
        results.sort(key=lambda p: (p["quantity"], p["name"].lower()))
    elif sort_by == "price":
        results.sort(key=lambda p: (p["unit_price"], p["name"].lower()))
    else:
        results.sort(key=lambda p: p["name"].lower())
    return True, results


# stk3


def edit_product(products: list, product_id: str, changes: dict) -> tuple:
    """STK3 edit a product
    changes is a dict of field -> new value
    only fields in EDITABLE_FIELDS can be edited
    if any change is invalid nothing is changed
    returns (True, product) or (False, error)
    """
    product = _find_product(products, product_id)
    if product is None or not product["active"]:
        return False, f"No product with ID '{product_id}'."

    before_state = dict(product) # save old state

    if not changes:
        return False, "No changes given."
    for field in changes:
        if field not in EDITABLE_FIELDS:
            if field == "quantity":
                return False, "Quantity can't be edited directly; " \
                              "record a stock movement or stock take instead."
            return False, f"'{field}' can't be edited."

    cleaned = {}
    for field, value in changes.items():
        if field in ("name", "category"):
            value = (value or "").strip()
            limit = (MAX_NAME_LENGTH if field == "name"
                     else MAX_CATEGORY_LENGTH)
            if not value:
                return False, f"{field.capitalize()} can't be empty."
            if len(value) > limit:
                return False, f"{field.capitalize()} must be {limit} " \
                              f"characters or less."
            if field == "name" and _name_taken(products, value, product_id):
                return False, f"A product called {value} already exists. "
        elif field == "unit_price":
            value, error = _check_price(value)
            if error:
                return False, error
        elif field == "reorder_level":
            value, error = _check_whole_number(value, "Reorder level")
            if error:
                return False, error
        elif field == "supplier_id":
            value = (value or "").strip()
            if value and not (value[0] == "S" and value[1:].isdigit()):
                return False, "Supplier ID must look like S001."
        cleaned[field] = value

    product.update(cleaned)
    audit.log_event(
        action = "EDIT_PRODUCT",
        product = product["name"],
        details = f"Product ID: {product['product_id']}",
        user = "",
        before = str(before_state),
        after = str(product)
    )
    return True, product


def remove_product(products: list, product_id: str) -> tuple:
    """STK3 remove a product by marking it inactive, its history is kept
    returns (True, product) or (False, error)
    """
    product = _find_product(products, product_id)
    if product is None:
        return False, f"No product with ID '{product_id}'."

    before_state = dict(product)

    if not product["active"]:
        return False, f"Product '{product_id}' has already been removed."
    product["active"] = False

    audit.log_event(
        action = "REMOVE_PRODUCT",
        product = product["name"],
        details = f"Product ID: {product['product_id']}",
        user = "",
        before = str(before_state),
        after = str(product)
    )
    return True, product
