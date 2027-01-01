"""Concolic testing for STK1 to STK3 (inventory.py).

Technique: white-box, concolic (concrete + symbolic) testing (research
component). Instead of building the whole symbolic tree first, the
function is run with one ordinary concrete input while its path condition
(PC) is recorded symbolically. The last condition of that PC that has not
been tried yet is negated, the new PC is solved for the next concrete
input, and the function is run again. This repeats (depth-first) until
every feasible path has been reached.

Each row below is one iteration: "negate" is the condition that was
negated to produce the row's input (the first row is the starting input),
"path" is the path reached, matching the symbolic tree in
the report (Appendix C). The test runs every iteration in order, checks its
result, and checks that every iteration reached a new path, so the search
explores each path exactly once.

Tools: unittest and unittest.mock (audit log replaced by a mock).
"""

import unittest
from unittest.mock import patch

from stock_control.inventory import (add_product, search_stock, edit_product,
                                     remove_product)


def product(product_id, name, price=4.99, quantity=120, reorder=20,
            active=True):
    return {"product_id": product_id, "name": name,
            "category": "Electronics", "unit_price": price,
            "quantity": quantity, "reorder_level": reorder,
            "supplier_id": "S001", "active": active}


def stock():
    return [product("P001", "USB cable"),
            product("P002", "HDMI cable", price=7.50, quantity=5,
                    reorder=10),
            product("P004", "Old item", active=False)]


def single():
    return [product("P001", "USB cable")]


class ConcolicCase(unittest.TestCase):

    def setUp(self):
        patcher = patch("stock_control.audit.log_event")
        patcher.start()
        self.addCleanup(patcher.stop)

    def run_iterations(self, function, start, iterations):
        """Each iteration starts from the starting input and changes only
        what the negated condition needs."""
        reached = []
        for number, step in enumerate(iterations, start=1):
            with self.subTest(iteration=number, negate=step["negate"]):
                args = dict(start)
                args["products"] = step.get("products", stock)()
                args.update(step.get("args", {}))
                ok, result = function(**args)
                self.assertEqual(ok, step["ok"])
                if not ok:
                    self.assertIn(step["error"], result.lower())
                elif "check" in step:
                    step["check"](self, result)
                self.assertNotIn(step["path"], reached)
                reached.append(step["path"])
        self.assertEqual(len(reached), len(iterations))


# STK1: start with a valid product, PC = not c1 and ... and not c9
ADD_START = {"name": "Mouse", "category": "Electronics", "unit_price": 9.99,
             "quantity": 10, "reorder_level": 2, "supplier_id": "S001"}
ADD_ITERATIONS = [
    {"negate": "start", "path": "A10", "ok": True},
    {"negate": "R valid -> R = -1", "args": {"reorder_level": -1},
     "path": "A9", "ok": False, "error": "reorder level"},
    {"negate": "Q valid -> Q = 'ten'", "args": {"quantity": "ten"},
     "path": "A8", "ok": False, "error": "quantity"},
    {"negate": "P valid -> P = 'abc'", "args": {"unit_price": "abc"},
     "path": "A7", "ok": False, "error": "unit price"},
    {"negate": "not name_taken(N) -> N = 'HDMI CABLE'",
     "args": {"name": "HDMI CABLE"}, "path": "A6", "ok": False,
     "error": "already exists"},
    {"negate": "S valid -> S = 'S1A'", "args": {"supplier_id": "S1A"},
     "path": "A5", "ok": False, "error": "supplier id"},
    {"negate": "len(C) <= 30 -> C = 'c' * 31", "args": {"category": "c" * 31},
     "path": "A4", "ok": False, "error": "category must be"},
    {"negate": "C != '' -> C = '   '", "args": {"category": "   "},
     "path": "A3", "ok": False, "error": "category is required"},
    {"negate": "len(N) <= 50 -> N = 'n' * 51", "args": {"name": "n" * 51},
     "path": "A2", "ok": False, "error": "product name must be"},
    {"negate": "N != '' -> N = None", "args": {"name": None}, "path": "A1",
     "ok": False, "error": "name required"},
]

# STK2: start with keyword 'usb' on one product
SEARCH_START = {"keyword": "usb", "category": "", "low_stock_only": False,
                "sort_by": "name"}
SEARCH_ITERATIONS = [
    {"negate": "start", "products": single, "path": "S7", "ok": True,
     "check": lambda t, r: t.assertEqual(len(r), 1)},
    {"negate": "not L -> L = True (quantity 120 > reorder 20)",
     "args": {"low_stock_only": True}, "products": single, "path": "S6",
     "ok": True, "check": lambda t, r: t.assertEqual(r, [])},
    {"negate": "C == '' -> C = 'Toys'", "args": {"category": "Toys"},
     "products": single, "path": "S5", "ok": True,
     "check": lambda t, r: t.assertEqual(r, [])},
    {"negate": "K in name -> K = 'mouse'", "args": {"keyword": "mouse"},
     "products": single, "path": "S4", "ok": True,
     "check": lambda t, r: t.assertEqual(r, [])},
    {"negate": "p.active -> removed product",
     "products": lambda: [product("P001", "USB cable", active=False)],
     "path": "S3", "ok": True, "check": lambda t, r: t.assertEqual(r, [])},
    {"negate": "S == 'name' -> S = 'price'",
     "args": {"keyword": "", "sort_by": "price"}, "path": "S9", "ok": True,
     "check": lambda t, r: t.assertEqual(r[0]["product_id"], "P001")},
    {"negate": "S != 'quantity' -> S = 'quantity'",
     "args": {"keyword": "", "sort_by": "quantity"}, "path": "S8",
     "ok": True,
     "check": lambda t, r: t.assertEqual(r[0]["product_id"], "P002")},
    {"negate": "len(K) <= 50 -> K = 'k' * 51", "args": {"keyword": "k" * 51},
     "path": "S2", "ok": False, "error": "search keywords"},
    {"negate": "S valid -> S = 'size'", "args": {"sort_by": "size"},
     "path": "S1", "ok": False, "error": "sort_by must"},
]

# STK3 edit: start with a valid price change
EDIT_START = {"product_id": "P001", "changes": {"unit_price": 5.49}}
EDIT_ITERATIONS = [
    {"negate": "start", "path": "E12", "ok": True,
     "check": lambda t, r: t.assertEqual(r["unit_price"], 5.49)},
    {"negate": "price valid -> price = -0.01",
     "args": {"changes": {"unit_price": -0.01}}, "path": "E9", "ok": False,
     "error": "unit price"},
    {"negate": "f == 'unit_price' -> f = 'reorder_level', value 1.5",
     "args": {"changes": {"reorder_level": 1.5}}, "path": "E10",
     "ok": False, "error": "reorder level"},
    {"negate": "f == 'reorder_level' -> f = 'supplier_id', value 'ABC'",
     "args": {"changes": {"supplier_id": "ABC"}}, "path": "E11",
     "ok": False, "error": "supplier id"},
    {"negate": "f not in (name, category) -> f = 'name', value 'HDMI cable'",
     "args": {"changes": {"name": "HDMI cable"}}, "path": "E8", "ok": False,
     "error": "already exists"},
    {"negate": "len(v) <= limit -> v = 'n' * 51",
     "args": {"changes": {"name": "n" * 51}}, "path": "E7", "ok": False,
     "error": "name must be 50"},
    {"negate": "v != '' -> v = ''", "args": {"changes": {"name": ""}},
     "path": "E6", "ok": False, "error": "name can't be empty"},
    {"negate": "f editable -> f = 'barcode'",
     "args": {"changes": {"barcode": "123"}}, "path": "E5", "ok": False,
     "error": "can't be edited"},
    {"negate": "f != 'quantity' -> f = 'quantity'",
     "args": {"changes": {"quantity": 1}}, "path": "E4", "ok": False,
     "error": "quantity can't be edited"},
    {"negate": "CH != {} -> CH = {}", "args": {"changes": {}}, "path": "E3",
     "ok": False, "error": "no changes"},
    {"negate": "p.active -> I = 'P004'", "args": {"product_id": "P004"},
     "path": "E2", "ok": False, "error": "no product"},
    {"negate": "found -> I = 'P123'", "args": {"product_id": "P123"},
     "path": "E1", "ok": False, "error": "no product"},
]

# STK3 remove: start with an active product
REMOVE_ITERATIONS = [
    {"negate": "start", "args": {"product_id": "P002"}, "path": "R3",
     "ok": True, "check": lambda t, r: t.assertFalse(r["active"])},
    {"negate": "p.active -> I = 'P004'", "args": {"product_id": "P004"},
     "path": "R2", "ok": False, "error": "already been removed"},
    {"negate": "found -> I = ''", "args": {"product_id": ""}, "path": "R1",
     "ok": False, "error": "no product"},
]


class TestConcolicAddProduct(ConcolicCase):
    def test_explores_every_path(self):
        self.run_iterations(add_product, ADD_START, ADD_ITERATIONS)


class TestConcolicSearchStock(ConcolicCase):
    def test_explores_every_path(self):
        self.run_iterations(search_stock, SEARCH_START, SEARCH_ITERATIONS)


class TestConcolicEditProduct(ConcolicCase):
    def test_explores_every_path(self):
        self.run_iterations(edit_product, EDIT_START, EDIT_ITERATIONS)


class TestConcolicRemoveProduct(ConcolicCase):
    def test_explores_every_path(self):
        self.run_iterations(remove_product, {}, REMOVE_ITERATIONS)


if __name__ == "__main__":
    unittest.main()
