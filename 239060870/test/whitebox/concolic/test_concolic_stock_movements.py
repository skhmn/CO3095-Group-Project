"""Concolic testing for STK4, STK5, STK6 and STK9 (stock_movements.py).

Technique: white-box, concolic (concrete + symbolic) testing (research
component). The function is run with a concrete starting input while its
path condition (PC) is recorded. The last untried condition in the PC is
negated, solved for the next input, and the function is run again,
depth-first, until every feasible path has been reached. Each row is one
iteration; "negate" is the condition negated to get its input and "path"
the path reached (see the report (Appendix C)). The test checks every
result and that each iteration reaches a new path.

Tools: unittest.
"""

import unittest
from datetime import date, timedelta

from stock_control.stock_movements import (record_incoming, record_outgoing,
                                           get_low_stock_alerts,
                                           record_stock_take)

TOMORROW = (date.today() + timedelta(days=1)).isoformat()


def product(product_id, name, quantity=120, reorder=20, active=True):
    return {"product_id": product_id, "name": name, "category": "Cables",
            "unit_price": 1.0, "quantity": quantity,
            "reorder_level": reorder, "supplier_id": "S001",
            "active": active}


def stock():
    return [product("P001", "USB cable"),
            product("P002", "HDMI cable", quantity=5, reorder=10),
            product("P004", "Old item", active=False)]


def one(**kwargs):
    return lambda: [product("P001", "USB cable", **kwargs)]


class ConcolicCase(unittest.TestCase):

    def run_iterations(self, function, start, iterations,
                       with_movements=True):
        reached = []
        for number, step in enumerate(iterations, start=1):
            with self.subTest(iteration=number, negate=step["negate"]):
                args = dict(start)
                args["products"] = step.get("products", stock)()
                if with_movements:
                    args["movements"] = step.get("movements", lambda: [])()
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


# STK4: start with a valid delivery of 25
IN_START = {"product_id": "P001", "quantity": 25, "user": "sd608",
            "reference": "PO100", "when": "2026-12-01"}
IN_ITERATIONS = [
    {"negate": "start", "path": "I9", "ok": True,
     "check": lambda t, r: t.assertEqual(r["stock_after"], 145)},
    {"negate": "stock + Q <= 1000000 -> stock = 999990",
     "products": one(quantity=999990), "path": "I8", "ok": False,
     "error": "can't go above"},
    {"negate": "W valid -> W = '2026-13-01'", "args": {"when": "2026-13-01"},
     "path": "I7", "ok": False, "error": "format"},
    {"negate": "REF not recorded -> movement PO100 for P001 exists",
     "movements": lambda: [{"movement_id": "M0001", "product_id": "P001",
                            "reference": "PO100"}],
     "path": "I6", "ok": False, "error": "already been recorded"},
    {"negate": "REF format ok -> REF = 'INV100'",
     "args": {"reference": "INV100"}, "path": "I5", "ok": False,
     "error": "must look like"},
    {"negate": "len(REF) <= 20 -> REF = 'DN' + '9' * 19",
     "args": {"reference": "DN" + "9" * 19}, "path": "I4", "ok": False,
     "error": "reference must be 20"},
    {"negate": "U != '' -> U = '  '", "args": {"user": "  "}, "path": "I3",
     "ok": False, "error": "user"},
    {"negate": "Q valid -> Q = 100001", "args": {"quantity": 100001},
     "path": "I2", "ok": False, "error": "quantity"},
    {"negate": "found -> I = 'P999'", "args": {"product_id": "P999"},
     "path": "I1", "ok": False, "error": "no product"},
]

# STK5: start with a sale of 3
OUT_START = {"product_id": "P001", "quantity": 3, "reason": "sale",
             "user": "sd608", "note": "", "when": ""}
OUT_ITERATIONS = [
    {"negate": "start", "path": "O9", "ok": True,
     "check": lambda t, r: t.assertEqual(r["type"], "outgoing")},
    {"negate": "RS == 'sale' -> RS = 'damaged', NT = 'dropped'",
     "args": {"reason": "damaged", "note": "dropped"}, "path": "O10",
     "ok": True, "check": lambda t, r: t.assertEqual(r["type"], "damaged")},
    {"negate": "Q <= stock -> Q = 121", "args": {"quantity": 121},
     "path": "O8", "ok": False, "error": "not enough stock"},
    {"negate": "W valid -> W = tomorrow", "args": {"when": TOMORROW},
     "path": "O7", "ok": False, "error": "future"},
    {"negate": "U != '' -> U = None", "args": {"user": None}, "path": "O6",
     "ok": False, "error": "user"},
    {"negate": "len(NT) <= 200 -> NT = 'x' * 201", "args": {"note": "x" * 201},
     "path": "O5", "ok": False, "error": "note must be"},
    {"negate": "RS == 'sale' or NT != '' -> RS = 'other', NT = ''",
     "args": {"reason": "other"}, "path": "O4", "ok": False,
     "error": "note is required"},
    {"negate": "RS valid -> RS = 'gift'", "args": {"reason": "gift"},
     "path": "O3", "ok": False, "error": "reason must be"},
    {"negate": "Q valid -> Q = 2.5", "args": {"quantity": 2.5}, "path": "O2",
     "ok": False, "error": "quantity"},
    {"negate": "p.active -> I = 'P004'", "args": {"product_id": "P004"},
     "path": "O1", "ok": False, "error": "no product"},
]

# STK6: start with a product that is low (8 of 10)
ALERT_START = {"category": "cables", "supplier_id": "s001", "level": "all"}
ALERT_ITERATIONS = [
    {"negate": "start", "products": one(quantity=8, reorder=10),
     "path": "L8", "ok": True,
     "check": lambda t, r: t.assertEqual(r[0]["severity"], "low")},
    {"negate": "L == 'all' -> L = 'critical'", "args": {"level": "critical"},
     "products": one(quantity=8, reorder=10), "path": "L9", "ok": True,
     "check": lambda t, r: t.assertEqual(r, [])},
    {"negate": "quantity > reorder // 2 -> quantity = 4",
     "products": one(quantity=4, reorder=10), "path": "L7", "ok": True,
     "check": lambda t, r: t.assertEqual(r[0]["severity"], "critical")},
    {"negate": "quantity != 0 -> quantity = 0",
     "products": one(quantity=0, reorder=10), "path": "L6", "ok": True,
     "check": lambda t, r: t.assertEqual(r[0]["severity"], "out")},
    {"negate": "low -> quantity = 11", "products": one(quantity=11,
                                                       reorder=10),
     "path": "L5", "ok": True, "check": lambda t, r: t.assertEqual(r, [])},
    {"negate": "supplier matches -> S = 'S009'",
     "args": {"supplier_id": "S009"}, "products": one(quantity=8,
                                                      reorder=10),
     "path": "L4", "ok": True, "check": lambda t, r: t.assertEqual(r, [])},
    {"negate": "category matches -> C = 'tools'",
     "args": {"category": "tools"},
     "products": one(quantity=8, reorder=10), "path": "L3", "ok": True,
     "check": lambda t, r: t.assertEqual(r, [])},
    {"negate": "p.active -> removed product",
     "products": one(quantity=8, reorder=10, active=False), "path": "L2",
     "ok": True, "check": lambda t, r: t.assertEqual(r, [])},
    {"negate": "L valid -> L = 'high'", "args": {"level": "high"},
     "path": "L1", "ok": False, "error": "level must be"},
]

# STK9: start with one count that is 5 short
TAKE_START = {"counts": {"P002": 0}, "user": "sd608", "reason": "year end",
              "when": "2026-12-01"}
TAKE_ITERATIONS = [
    {"negate": "start", "path": "T9", "ok": True,
     "check": lambda t, r: t.assertEqual(r[0]["difference"], -5)},
    {"negate": "difference != 0 -> count = 5", "args": {"counts": {"P002": 5}},
     "path": "T8", "ok": True,
     "check": lambda t, r: t.assertEqual(r[0]["difference"], 0)},
    {"negate": "count valid -> count = '5'", "args": {"counts": {"P002": "5"}},
     "path": "T7", "ok": False, "error": "count for"},
    {"negate": "found -> id = 'P999'", "args": {"counts": {"P999": 5}},
     "path": "T6", "ok": False, "error": "no product"},
    {"negate": "W valid -> W = 'yesterday'", "args": {"when": "yesterday"},
     "path": "T5", "ok": False, "error": "format"},
    {"negate": "len(RS) <= 200 -> RS = 'y' * 201",
     "args": {"reason": "y" * 201},
     "path": "T4", "ok": False, "error": "reason must be"},
    {"negate": "RS != '' -> RS = None", "args": {"reason": None},
     "path": "T3", "ok": False, "error": "reason for stock take"},
    {"negate": "U != '' -> U = ''", "args": {"user": ""}, "path": "T2",
     "ok": False, "error": "user"},
    {"negate": "CT != {} -> CT = {}", "args": {"counts": {}}, "path": "T1",
     "ok": False, "error": "at least one"},
]


class TestConcolicRecordIncoming(ConcolicCase):
    def test_explores_every_path(self):
        self.run_iterations(record_incoming, IN_START, IN_ITERATIONS)


class TestConcolicRecordOutgoing(ConcolicCase):
    def test_explores_every_path(self):
        self.run_iterations(record_outgoing, OUT_START, OUT_ITERATIONS)


class TestConcolicLowStockAlerts(ConcolicCase):
    def test_explores_every_path(self):
        self.run_iterations(get_low_stock_alerts, ALERT_START,
                            ALERT_ITERATIONS, with_movements=False)


class TestConcolicStockTake(ConcolicCase):
    def test_explores_every_path(self):
        self.run_iterations(record_stock_take, TAKE_START, TAKE_ITERATIONS)


if __name__ == "__main__":
    unittest.main()
