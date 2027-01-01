"""Concolic testing for STK7 and STK8 (stock_reports.py).

Technique: white-box, concolic (concrete + symbolic) testing (research
component). Run with a concrete starting input, record the path condition
(PC), negate the last untried condition, solve for the next input and run
again, depth-first, until every feasible path is reached. Each row is one
iteration; "negate" is the condition negated to get its input and "path"
the path reached (see the report (Appendix C)).

Tools: unittest.
"""

import unittest

from stock_control.stock_reports import (get_movement_history,
                                         stock_valuation_report)


def product(product_id, name, quantity=120, supplier="S001", active=True):
    return {"product_id": product_id, "name": name,
            "category": "Electronics", "unit_price": 4.99,
            "quantity": quantity, "reorder_level": 20,
            "supplier_id": supplier, "active": active}


def products():
    return [product("P001", "USB cable"), product("P002", "HDMI cable")]


def movements():
    return [{"movement_id": "M0001", "product_id": "P001",
             "type": "incoming", "quantity": 10, "reference": "",
             "note": "", "user": "sd608", "date": "2026-12-10",
             "stock_after": 130}]


def one(**kwargs):
    return lambda: [product("P001", "USB cable", **kwargs)]


def empty(t, r):
    t.assertEqual(r, [])


def no_rows(t, r):
    t.assertEqual(r["rows"], [])


def row_name(name):
    return lambda t, r: t.assertEqual(r["rows"][0]["name"], name)


class ConcolicCase(unittest.TestCase):

    def run_iterations(self, function, start, iterations, with_movements):
        reached = []
        for number, step in enumerate(iterations, start=1):
            with self.subTest(iteration=number, negate=step["negate"]):
                args = dict(start)
                args["products"] = step.get("products", products)()
                if with_movements:
                    args["movements"] = movements()
                args.update(step.get("args", {}))
                ok, result = function(**args)
                self.assertEqual(ok, step["ok"])
                if not ok:
                    self.assertIn(step["error"], result.lower())
                else:
                    step["check"](self, result)
                self.assertNotIn(step["path"], reached)
                reached.append(step["path"])
        self.assertEqual(len(reached), len(iterations))


# STK7: start with every filter set and the movement inside them
HISTORY_START = {"product_id": "P001", "movement_type": "Incoming",
                 "start_date": "2026-12-01", "end_date": "2026-12-31"}
HISTORY_ITERATIONS = [
    {"negate": "start", "path": "H10", "ok": True,
     "check": lambda t, r: t.assertEqual(r[0]["movement_id"], "M0001")},
    {"negate": "m.date <= ED -> ED = '2026-12-05'",
     "args": {"end_date": "2026-12-05", "start_date": ""}, "path": "H9",
     "ok": True, "check": empty},
    {"negate": "m.date >= SD -> SD = '2026-12-15'",
     "args": {"start_date": "2026-12-15"}, "path": "H8", "ok": True,
     "check": empty},
    {"negate": "m.type == T -> T = 'adjustment'",
     "args": {"movement_type": "adjustment"}, "path": "H7", "ok": True,
     "check": empty},
    {"negate": "m.product_id == I -> I = 'P002'",
     "args": {"product_id": "P002"}, "path": "H6", "ok": True,
     "check": empty},
    {"negate": "SD <= ED -> SD = '2026-12-31', ED = '2026-12-01'",
     "args": {"start_date": "2026-12-31", "end_date": "2026-12-01"},
     "path": "H5", "ok": False, "error": "can't be after"},
    {"negate": "ED valid -> ED = '2026-02-30'",
     "args": {"end_date": "2026-02-30"}, "path": "H4", "ok": False,
     "error": "end date must"},
    {"negate": "SD valid -> SD = '1 Dec'", "args": {"start_date": "1 Dec"},
     "path": "H3", "ok": False, "error": "start date must"},
    {"negate": "T valid -> T = 'refund'", "args": {"movement_type": "refund"},
     "path": "H2", "ok": False, "error": "movement type"},
    {"negate": "I exists -> I = 'X1'", "args": {"product_id": "X1"},
     "path": "H1", "ok": False, "error": "no product"},
]

# STK8: start grouping by supplier, product has a supplier
VALUE_START = {"category": "electronics", "group_by": "supplier",
               "include_zero_stock": False}
VALUE_ITERATIONS = [
    {"negate": "start", "products": one(), "path": "V7", "ok": True,
     "check": row_name("S001")},
    {"negate": "p.supplier != '' -> supplier = ''",
     "products": one(supplier=""), "path": "V8", "ok": True,
     "check": row_name("No supplier")},
    {"negate": "G != 'category' -> G = 'category'",
     "args": {"group_by": "category"}, "products": one(), "path": "V6",
     "ok": True, "check": row_name("Electronics")},
    {"negate": "G != 'product' -> G = 'product'",
     "args": {"group_by": "product"}, "products": one(), "path": "V5",
     "ok": True, "check": row_name("P001 USB cable")},
    {"negate": "quantity != 0 -> quantity = 0", "products": one(quantity=0),
     "path": "V4", "ok": True, "check": no_rows},
    {"negate": "category matches -> C = 'food'", "args": {"category": "food"},
     "products": one(), "path": "V3", "ok": True, "check": no_rows},
    {"negate": "p.active -> removed product", "products": one(active=False),
     "path": "V2", "ok": True, "check": no_rows},
    {"negate": "G valid -> G = 'month'", "args": {"group_by": "month"},
     "path": "V1", "ok": False, "error": "group_by must"},
]


class TestConcolicMovementHistory(ConcolicCase):
    def test_explores_every_path(self):
        self.run_iterations(get_movement_history, HISTORY_START,
                            HISTORY_ITERATIONS, with_movements=True)


class TestConcolicValuationReport(ConcolicCase):
    def test_explores_every_path(self):
        self.run_iterations(stock_valuation_report, VALUE_START,
                            VALUE_ITERATIONS, with_movements=False)


if __name__ == "__main__":
    unittest.main()
