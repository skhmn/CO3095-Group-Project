"""Symbolic execution tests for STK4, STK5, STK6 and STK9
(stock_movements.py).

Technique: white-box, symbolic execution (research component). Inputs are
symbols (for example Q for the quantity). At every if-statement the path
splits in two and the condition is added to the path condition (PC). Each
path's PC is solved by hand for concrete values, and the test checks that
those values follow that path. Loops are bounded to one item (k = 1).
The trees and PCs are in the report (Appendix C).

Tools: unittest.
"""

import unittest
from datetime import date, timedelta

from stock_control.stock_movements import (record_incoming, record_outgoing,
                                           get_low_stock_alerts,
                                           record_stock_take)

TOMORROW = (date.today() + timedelta(days=1)).isoformat()


def product(product_id, name, quantity=120, reorder=20, category="Cables",
            supplier="S001", active=True):
    return {"product_id": product_id, "name": name, "category": category,
            "unit_price": 1.0, "quantity": quantity,
            "reorder_level": reorder, "supplier_id": supplier,
            "active": active}


def stock():
    return [product("P001", "USB cable"),
            product("P002", "HDMI cable", quantity=5, reorder=10),
            product("P004", "Old item", active=False)]


def one(**kwargs):
    """A list holding a single product, used to bound loops to k = 1."""
    return lambda: [product("P001", "USB cable", **kwargs)]


class SymbolicCase(unittest.TestCase):

    def run_paths(self, function, base, paths, with_movements=True):
        for path in paths:
            with self.subTest(path=path["id"], pc=path["pc"]):
                args = dict(base)
                args["products"] = path.get("products", stock)()
                if with_movements:
                    args["movements"] = path.get("movements",
                                                 lambda: [])()
                args.update(path.get("args", {}))
                ok, result = function(**args)
                self.assertEqual(ok, path["ok"])
                if not ok:
                    self.assertIn(path["error"], result.lower())
                elif "check" in path:
                    path["check"](self, result, args)


# STK4 record_incoming(products, movements, I, Q, U, REF, W)
IN_BASE = {"product_id": "P001", "quantity": 10, "user": "sd608",
           "reference": "", "when": ""}
IN_PATHS = [
    {"id": "I1", "pc": "find_active(I) is None", "solve": "I = 'P004'",
     "args": {"product_id": "P004"}, "ok": False, "error": "no product"},
    {"id": "I2", "pc": "found and Q not whole or Q < 1 or Q > 100000",
     "solve": "Q = 0", "args": {"quantity": 0}, "ok": False,
     "error": "quantity"},
    {"id": "I3", "pc": "... and Q valid and U == ''", "solve": "U = ''",
     "args": {"user": ""}, "ok": False, "error": "user"},
    {"id": "I4", "pc": "... and U != '' and len(REF) > 20",
     "solve": "REF = 'PO' + '1' * 19", "args": {"reference": "PO" + "1" * 19},
     "ok": False, "error": "reference must be 20"},
    {"id": "I5", "pc": "... and REF != '' and not (REF[:2] in (PO, DN) "
     "and REF[2:].isdigit())", "solve": "REF = 'XX12'",
     "args": {"reference": "XX12"}, "ok": False, "error": "must look like"},
    {"id": "I6", "pc": "... and loop: m.reference == REF and "
     "m.product_id == I", "solve": "REF = 'PO12', movement PO12 for P001",
     "args": {"reference": "PO12"},
     "movements": lambda: [{"movement_id": "M0001", "product_id": "P001",
                            "reference": "PO12"}],
     "ok": False, "error": "already been recorded"},
    {"id": "I7", "pc": "... and W != '' and W not a date or W > today",
     "solve": f"W = '{TOMORROW}'", "args": {"when": TOMORROW}, "ok": False,
     "error": "future"},
    {"id": "I8", "pc": "... and stock + Q > 1000000",
     "solve": "stock = 950000, Q = 100000", "args": {"quantity": 100000},
     "products": one(quantity=950000), "ok": False,
     "error": "can't go above"},
    {"id": "I9", "pc": "every condition above False",
     "solve": "I = 'P001', Q = 10, U = 'sd608', REF = 'DN7'",
     "args": {"reference": "DN7"}, "ok": True,
     "check": lambda t, r, a: (t.assertEqual(r["stock_after"], 130),
                               t.assertEqual(r["reference"], "DN7"))},
]

# STK5 record_outgoing(products, movements, I, Q, RS, U, NT, W)
OUT_BASE = {"product_id": "P001", "quantity": 10, "reason": "sale",
            "user": "sd608", "note": "", "when": ""}
OUT_PATHS = [
    {"id": "O1", "pc": "find_active(I) is None", "solve": "I = 'P999'",
     "args": {"product_id": "P999"}, "ok": False, "error": "no product"},
    {"id": "O2", "pc": "found and Q invalid", "solve": "Q = 'ten'",
     "args": {"quantity": "ten"}, "ok": False, "error": "quantity"},
    {"id": "O3", "pc": "... and RS not in OUTGOING_REASONS",
     "solve": "RS = 'stolen'", "args": {"reason": "stolen"}, "ok": False,
     "error": "reason must be"},
    {"id": "O4", "pc": "... and RS != 'sale' and NT == ''",
     "solve": "RS = 'damaged', NT = ''", "args": {"reason": "damaged"},
     "ok": False, "error": "note is required"},
    {"id": "O5", "pc": "... and len(NT) > 200",
     "solve": "RS = 'damaged', NT = 'n' * 201",
     "args": {"reason": "damaged", "note": "n" * 201}, "ok": False,
     "error": "note must be"},
    {"id": "O6", "pc": "... and U == ''", "solve": "U = ''",
     "args": {"user": ""}, "ok": False, "error": "user"},
    {"id": "O7", "pc": "... and W invalid", "solve": "W = '30/12/2026'",
     "args": {"when": "30/12/2026"}, "ok": False, "error": "format"},
    {"id": "O8", "pc": "... and Q > stock", "solve": "I = 'P002' (5), Q = 6",
     "args": {"product_id": "P002", "quantity": 6}, "ok": False,
     "error": "not enough stock"},
    {"id": "O9", "pc": "every condition above False and RS == 'sale'",
     "solve": "RS = 'sale', Q = 10", "ok": True,
     "check": lambda t, r, a: (t.assertEqual(r["type"], "outgoing"),
                               t.assertEqual(r["stock_after"], 110))},
    {"id": "O10", "pc": "every condition above False and RS != 'sale'",
     "solve": "RS = 'expired', NT = 'past date'",
     "args": {"reason": "expired", "note": "past date"}, "ok": True,
     "check": lambda t, r, a: t.assertEqual(r["type"], "expired")},
]

# STK6 get_low_stock_alerts(products, C, S, L) with one product
ALERT_BASE = {"category": "", "supplier_id": "", "level": "all"}
ALERT_PATHS = [
    {"id": "L1", "pc": "L not in (all, out, critical, low)",
     "solve": "L = 'urgent'", "args": {"level": "urgent"}, "ok": False,
     "error": "level must be"},
    {"id": "L2", "pc": "L valid, loop: not p.active",
     "solve": "removed product", "products": one(quantity=0, active=False),
     "ok": True, "check": lambda t, r, a: t.assertEqual(r, [])},
    {"id": "L3", "pc": "p.active and C != '' and p.category != C",
     "solve": "C = 'Paper'", "args": {"category": "Paper"},
     "products": one(quantity=0), "ok": True,
     "check": lambda t, r, a: t.assertEqual(r, [])},
    {"id": "L4", "pc": "... and S != '' and p.supplier != S",
     "solve": "S = 'S002'", "args": {"supplier_id": "S002"},
     "products": one(quantity=0), "ok": True,
     "check": lambda t, r, a: t.assertEqual(r, [])},
    {"id": "L5", "pc": "... and p.quantity > p.reorder",
     "solve": "quantity 120, reorder 20", "products": one(), "ok": True,
     "check": lambda t, r, a: t.assertEqual(r, [])},
    {"id": "L6", "pc": "... low and p.quantity == 0", "solve": "quantity 0",
     "products": one(quantity=0), "ok": True,
     "check": lambda t, r, a: t.assertEqual(r[0]["severity"], "out")},
    {"id": "L7", "pc": "... low and 0 < p.quantity <= reorder // 2",
     "solve": "quantity 5, reorder 10", "products": one(quantity=5,
                                                        reorder=10),
     "ok": True,
     "check": lambda t, r, a: t.assertEqual(r[0]["severity"], "critical")},
    {"id": "L8", "pc": "... low and reorder // 2 < p.quantity <= reorder",
     "solve": "quantity 8, reorder 10", "products": one(quantity=8,
                                                        reorder=10),
     "ok": True,
     "check": lambda t, r, a: t.assertEqual(r[0]["severity"], "low")},
    {"id": "L9", "pc": "... L != 'all' and severity != L",
     "solve": "L = 'out', quantity 8, reorder 10", "args": {"level": "out"},
     "products": one(quantity=8, reorder=10), "ok": True,
     "check": lambda t, r, a: t.assertEqual(r, [])},
]

# STK9 record_stock_take(products, movements, CT, U, RS, W)
TAKE_BASE = {"counts": {"P001": 118}, "user": "sd608",
             "reason": "monthly count", "when": ""}
TAKE_PATHS = [
    {"id": "T1", "pc": "CT == {}", "solve": "CT = {}",
     "args": {"counts": {}}, "ok": False, "error": "at least one"},
    {"id": "T2", "pc": "CT != {} and U == ''", "solve": "U = ''",
     "args": {"user": ""}, "ok": False, "error": "user"},
    {"id": "T3", "pc": "... and RS == ''", "solve": "RS = ''",
     "args": {"reason": ""}, "ok": False, "error": "reason for stock take"},
    {"id": "T4", "pc": "... and len(RS) > 200", "solve": "RS = 'r' * 201",
     "args": {"reason": "r" * 201}, "ok": False, "error": "reason must be"},
    {"id": "T5", "pc": "... and W invalid", "solve": f"W = '{TOMORROW}'",
     "args": {"when": TOMORROW}, "ok": False, "error": "future"},
    {"id": "T6", "pc": "... loop: find_active(id) is None",
     "solve": "CT = {'P004': 1}", "args": {"counts": {"P004": 1}},
     "ok": False, "error": "no product"},
    {"id": "T7", "pc": "... and count not int or not 0 <= count <= "
     "1000000", "solve": "CT = {'P001': -1}",
     "args": {"counts": {"P001": -1}}, "ok": False, "error": "count for"},
    {"id": "T8", "pc": "every check False and count - stock == 0",
     "solve": "CT = {'P001': 120}", "args": {"counts": {"P001": 120}},
     "ok": True,
     "check": lambda t, r, a: (t.assertEqual(r[0]["difference"], 0),
                               t.assertEqual(a["movements"], []))},
    {"id": "T9", "pc": "every check False and count - stock != 0",
     "solve": "CT = {'P001': 118}", "ok": True,
     "check": lambda t, r, a: (t.assertEqual(r[0]["difference"], -2),
                               t.assertEqual(a["movements"][0]["type"],
                                             "adjustment"))},
]


class TestSymbolicRecordIncoming(SymbolicCase):
    def test_every_path(self):
        """9 paths: 8 error leaves and 1 success leaf."""
        self.run_paths(record_incoming, IN_BASE, IN_PATHS)


class TestSymbolicRecordOutgoing(SymbolicCase):
    def test_every_path(self):
        """10 paths: 8 error leaves, sale and write-off success leaves."""
        self.run_paths(record_outgoing, OUT_BASE, OUT_PATHS)


class TestSymbolicLowStockAlerts(SymbolicCase):
    def test_every_path(self):
        """9 paths: 1 error, 4 filters, 3 severities, 1 level filter."""
        self.run_paths(get_low_stock_alerts, ALERT_BASE, ALERT_PATHS,
                       with_movements=False)


class TestSymbolicStockTake(SymbolicCase):
    def test_every_path(self):
        """9 paths: 7 error leaves, difference zero and not zero."""
        self.run_paths(record_stock_take, TAKE_BASE, TAKE_PATHS)


if __name__ == "__main__":
    unittest.main()
