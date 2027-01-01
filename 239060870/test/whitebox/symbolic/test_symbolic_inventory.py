"""Symbolic execution tests for STK1 to STK3 (inventory.py).

Technique: white-box, symbolic execution (research component). Each input
is treated as a symbol (for example N for the name). The function is
followed line by line; at every if-statement the path splits into a True
branch and a False branch, and the condition is added to that path's
path condition (PC). Each leaf of the symbolic tree is one path. The PC of
every path is then solved by hand to get concrete input values, and the
test runs the function with those values and checks the expected result.

Loops are bounded to one product in the list (k = 1), so each loop body
adds one decision to the tree. The symbolic trees, path conditions and
solved values are written out in the report (Appendix C).

Each row below is one path: "pc" is its path condition, "solve" the values
that satisfy it, and "ok" / "error" / "check" the expected result.

Tools: unittest and unittest.mock (audit log replaced by a mock).
"""

import unittest
from unittest.mock import patch

from stock_control.inventory import (add_product, search_stock, edit_product,
                                     remove_product)


def product(product_id, name, category="Electronics", price=4.99,
            quantity=120, reorder=20, supplier="S001", active=True):
    return {"product_id": product_id, "name": name, "category": category,
            "unit_price": price, "quantity": quantity,
            "reorder_level": reorder, "supplier_id": supplier,
            "active": active}


def stock():
    """P001 and P002 active, P004 removed."""
    return [product("P001", "USB cable"),
            product("P002", "HDMI cable", price=7.50, quantity=5,
                    reorder=10),
            product("P004", "Old item", active=False)]


class SymbolicCase(unittest.TestCase):

    def setUp(self):
        patcher = patch("stock_control.audit.log_event")
        patcher.start()
        self.addCleanup(patcher.stop)

    def run_paths(self, function, base, paths):
        """Runs every path row. base holds the default arguments; each row
        changes only the arguments named in its "args"."""
        for path in paths:
            with self.subTest(path=path["id"], pc=path["pc"]):
                args = dict(base)
                args["products"] = path.get("products", stock)()
                args.update(path.get("args", {}))
                ok, result = function(**args)
                self.assertEqual(ok, path["ok"])
                if not ok:
                    self.assertIn(path["error"], result.lower())
                elif "check" in path:
                    path["check"](self, result, args)


# STK1 add_product(products, N, C, P, Q, R, S)
ADD_BASE = {"name": "Mouse", "category": "Electronics", "unit_price": 9.99,
            "quantity": 10, "reorder_level": 2, "supplier_id": "S001"}
ADD_PATHS = [
    {"id": "A1", "pc": "N == ''", "solve": "N = ''",
     "args": {"name": ""}, "ok": False, "error": "name required"},
    {"id": "A2", "pc": "N != '' and len(N) > 50", "solve": "N = 'A' * 51",
     "args": {"name": "A" * 51}, "ok": False,
     "error": "product name must be"},
    {"id": "A3", "pc": "1 <= len(N) <= 50 and C == ''", "solve": "C = ''",
     "args": {"category": ""}, "ok": False, "error": "category is required"},
    {"id": "A4", "pc": "... and len(C) > 30", "solve": "C = 'C' * 31",
     "args": {"category": "C" * 31}, "ok": False,
     "error": "category must be"},
    {"id": "A5", "pc": "... and S != '' and not (S[0] == 'S' and "
     "S[1:].isdigit())", "solve": "S = 'X12'",
     "args": {"supplier_id": "X12"}, "ok": False, "error": "supplier id"},
    {"id": "A6", "pc": "... and S valid and name_taken(N)",
     "solve": "N = 'usb cable' (P001 is 'USB cable')",
     "args": {"name": "usb cable"}, "ok": False, "error": "already exists"},
    {"id": "A7", "pc": "... and not name_taken(N) and P is not a number "
     "or P < 0", "solve": "P = -1",
     "args": {"unit_price": -1}, "ok": False, "error": "unit price"},
    {"id": "A8", "pc": "... and P >= 0 and Q not a whole number >= 0",
     "solve": "Q = -1", "args": {"quantity": -1}, "ok": False,
     "error": "quantity"},
    {"id": "A9", "pc": "... and Q valid and R not a whole number >= 0",
     "solve": "R = 2.5", "args": {"reorder_level": 2.5}, "ok": False,
     "error": "reorder level"},
    {"id": "A10", "pc": "every condition above False",
     "solve": "N = 'Mouse', C = 'Electronics', P = 9.99, Q = 10, R = 2, "
     "S = 'S001'", "ok": True,
     "check": lambda t, r, a: (t.assertEqual(r["product_id"], "P005"),
                               t.assertEqual(len(a["products"]), 4))},
]

# STK2 search_stock(products, K, C, L, S) with one product in the list
SEARCH_BASE = {"keyword": "", "category": "", "low_stock_only": False,
               "sort_by": "name"}
SEARCH_PATHS = [
    {"id": "S1", "pc": "S not in (name, quantity, price)",
     "solve": "S = 'colour'", "args": {"sort_by": "colour"}, "ok": False,
     "error": "sort_by must"},
    {"id": "S2", "pc": "S valid and len(K) > 50", "solve": "K = 'k' * 51",
     "args": {"keyword": "k" * 51}, "ok": False, "error": "search keywords"},
    {"id": "S3", "pc": "S valid, K ok, loop: not p.active",
     "solve": "list = [removed product]",
     "products": lambda: [product("P004", "Old item", active=False)],
     "ok": True, "check": lambda t, r, a: t.assertEqual(r, [])},
    {"id": "S4", "pc": "p.active and K != '' and K not in name and K not "
     "in id", "solve": "K = 'zzz'", "args": {"keyword": "zzz"},
     "products": lambda: [product("P001", "USB cable")], "ok": True,
     "check": lambda t, r, a: t.assertEqual(r, [])},
    {"id": "S5", "pc": "p.active and K matches and C != '' and "
     "p.category != C", "solve": "C = 'Stationery'",
     "args": {"category": "Stationery"},
     "products": lambda: [product("P001", "USB cable")], "ok": True,
     "check": lambda t, r, a: t.assertEqual(r, [])},
    {"id": "S6", "pc": "... and L and not (p.quantity <= p.reorder)",
     "solve": "L = True, quantity 120 > reorder 20",
     "args": {"low_stock_only": True},
     "products": lambda: [product("P001", "USB cable")], "ok": True,
     "check": lambda t, r, a: t.assertEqual(r, [])},
    {"id": "S7", "pc": "every filter False, S == 'name'",
     "solve": "K = 'usb', S = 'name'", "args": {"keyword": "usb"},
     "products": lambda: [product("P001", "USB cable")], "ok": True,
     "check": lambda t, r, a: t.assertEqual(
         [p["product_id"] for p in r], ["P001"])},
    {"id": "S8", "pc": "every filter False, S == 'quantity'",
     "solve": "S = 'quantity'", "args": {"sort_by": "quantity"},
     "ok": True, "check": lambda t, r, a: t.assertEqual(
         [p["product_id"] for p in r], ["P002", "P001"])},
    {"id": "S9", "pc": "every filter False, S == 'price'",
     "solve": "S = 'price'", "args": {"sort_by": "price"}, "ok": True,
     "check": lambda t, r, a: t.assertEqual(
         [p["product_id"] for p in r], ["P001", "P002"])},
]

# STK3 edit_product(products, I, CH) with one field in CH
EDIT_BASE = {"product_id": "P001", "changes": {"name": "USB-C cable"}}
EDIT_PATHS = [
    {"id": "E1", "pc": "find(I) is None", "solve": "I = 'P999'",
     "args": {"product_id": "P999"}, "ok": False, "error": "no product"},
    {"id": "E2", "pc": "find(I) found and not active", "solve": "I = 'P004'",
     "args": {"product_id": "P004"}, "ok": False, "error": "no product"},
    {"id": "E3", "pc": "active and CH == {}", "solve": "CH = {}",
     "args": {"changes": {}}, "ok": False, "error": "no changes"},
    {"id": "E4", "pc": "f not editable and f == 'quantity'",
     "solve": "CH = {'quantity': 5}", "args": {"changes": {"quantity": 5}},
     "ok": False, "error": "quantity can't be edited"},
    {"id": "E5", "pc": "f not editable and f != 'quantity'",
     "solve": "CH = {'colour': 'red'}",
     "args": {"changes": {"colour": "red"}}, "ok": False,
     "error": "can't be edited"},
    {"id": "E6", "pc": "f in (name, category) and v == ''",
     "solve": "CH = {'name': ''}", "args": {"changes": {"name": ""}},
     "ok": False, "error": "name can't be empty"},
    {"id": "E7", "pc": "f in (name, category) and len(v) > limit",
     "solve": "CH = {'category': 'C' * 31}",
     "args": {"changes": {"category": "C" * 31}}, "ok": False,
     "error": "category must be 30"},
    {"id": "E8", "pc": "f == 'name' and name_taken(v)",
     "solve": "CH = {'name': 'HDMI cable'}",
     "args": {"changes": {"name": "HDMI cable"}}, "ok": False,
     "error": "already exists"},
    {"id": "E9", "pc": "f == 'unit_price' and price invalid",
     "solve": "CH = {'unit_price': 'free'}",
     "args": {"changes": {"unit_price": "free"}}, "ok": False,
     "error": "unit price"},
    {"id": "E10", "pc": "f == 'reorder_level' and invalid",
     "solve": "CH = {'reorder_level': -3}",
     "args": {"changes": {"reorder_level": -3}}, "ok": False,
     "error": "reorder level"},
    {"id": "E11", "pc": "f == 'supplier_id' and v != '' and bad format",
     "solve": "CH = {'supplier_id': '12'}",
     "args": {"changes": {"supplier_id": "12"}}, "ok": False,
     "error": "supplier id"},
    {"id": "E12", "pc": "every condition above False",
     "solve": "CH = {'name': 'USB-C cable'}", "ok": True,
     "check": lambda t, r, a: t.assertEqual(r["name"], "USB-C cable")},
]

# STK3 remove_product(products, I)
REMOVE_PATHS = [
    {"id": "R1", "pc": "find(I) is None", "solve": "I = 'P999'",
     "args": {"product_id": "P999"}, "ok": False, "error": "no product"},
    {"id": "R2", "pc": "found and not active", "solve": "I = 'P004'",
     "args": {"product_id": "P004"}, "ok": False,
     "error": "already been removed"},
    {"id": "R3", "pc": "found and active", "solve": "I = 'P001'",
     "args": {"product_id": "P001"}, "ok": True,
     "check": lambda t, r, a: t.assertFalse(r["active"])},
]


class TestSymbolicAddProduct(SymbolicCase):
    def test_every_path(self):
        """10 paths: 9 error leaves and 1 success leaf."""
        self.run_paths(add_product, ADD_BASE, ADD_PATHS)


class TestSymbolicSearchStock(SymbolicCase):
    def test_every_path(self):
        """9 paths: 2 errors, 4 loop filters, 3 sort branches."""
        self.run_paths(search_stock, SEARCH_BASE, SEARCH_PATHS)


class TestSymbolicEditProduct(SymbolicCase):
    def test_every_path(self):
        """12 paths: 11 error leaves and 1 success leaf."""
        self.run_paths(edit_product, EDIT_BASE, EDIT_PATHS)


class TestSymbolicRemoveProduct(SymbolicCase):
    def test_every_path(self):
        """3 paths."""
        self.run_paths(remove_product, {}, REMOVE_PATHS)


if __name__ == "__main__":
    unittest.main()
