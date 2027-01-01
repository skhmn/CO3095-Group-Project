"""Symbolic execution tests for STK7 and STK8 (stock_reports.py).

Technique: white-box, symbolic execution (research component). Inputs are
symbols, every if-statement splits the path in two and adds its condition
to the path condition (PC), and each PC is solved by hand for concrete
values. Loops are bounded to one item (k = 1). The trees and PCs are in
the report (Appendix C).

Tools: unittest.
"""

import unittest

from stock_control.stock_reports import (get_movement_history,
                                         stock_valuation_report)


def product(product_id, name, quantity=120, category="Electronics",
            supplier="S001", active=True):
    return {"product_id": product_id, "name": name, "category": category,
            "unit_price": 4.99, "quantity": quantity, "reorder_level": 20,
            "supplier_id": supplier, "active": active}


def products():
    return [product("P001", "USB cable"), product("P002", "HDMI cable")]


def movements():
    """One movement, so the history loop runs once (k = 1)."""
    return [{"movement_id": "M0001", "product_id": "P001",
             "type": "incoming", "quantity": 10, "reference": "",
             "note": "", "user": "sd608", "date": "2026-12-10",
             "stock_after": 130}]


def one(**kwargs):
    return lambda: [product("P001", "USB cable", **kwargs)]


class SymbolicCase(unittest.TestCase):

    def run_paths(self, function, base, paths, with_movements):
        for path in paths:
            with self.subTest(path=path["id"], pc=path["pc"]):
                args = dict(base)
                args["products"] = path.get("products", products)()
                if with_movements:
                    args["movements"] = movements()
                args.update(path.get("args", {}))
                ok, result = function(**args)
                self.assertEqual(ok, path["ok"])
                if not ok:
                    self.assertIn(path["error"], result.lower())
                else:
                    path["check"](self, result)


def empty(t, r):
    t.assertEqual(r, [])


# STK7 get_movement_history(products, movements, I, T, SD, ED, NF)
HISTORY_BASE = {"product_id": "", "movement_type": "", "start_date": "",
                "end_date": ""}
HISTORY_PATHS = [
    {"id": "H1", "pc": "I != '' and I not a product", "solve": "I = 'P999'",
     "args": {"product_id": "P999"}, "ok": False, "error": "no product"},
    {"id": "H2", "pc": "T != '' and T not in MOVEMENT_TYPES",
     "solve": "T = 'sold'", "args": {"movement_type": "sold"}, "ok": False,
     "error": "movement type"},
    {"id": "H3", "pc": "SD != '' and SD not a date", "solve": "SD = '10/12'",
     "args": {"start_date": "10/12"}, "ok": False,
     "error": "start date must"},
    {"id": "H4", "pc": "SD ok and ED != '' and ED not a date",
     "solve": "ED = 'today'", "args": {"end_date": "today"}, "ok": False,
     "error": "end date must"},
    {"id": "H5", "pc": "SD != '' and ED != '' and SD > ED",
     "solve": "SD = '2026-12-20', ED = '2026-12-01'",
     "args": {"start_date": "2026-12-20", "end_date": "2026-12-01"},
     "ok": False, "error": "can't be after"},
    {"id": "H6", "pc": "loop: I != '' and m.product_id != I",
     "solve": "I = 'P002'", "args": {"product_id": "P002"}, "ok": True,
     "check": empty},
    {"id": "H7", "pc": "loop: T != '' and m.type != T",
     "solve": "T = 'outgoing'", "args": {"movement_type": "outgoing"},
     "ok": True, "check": empty},
    {"id": "H8", "pc": "loop: SD != '' and m.date < SD",
     "solve": "SD = '2026-12-11'", "args": {"start_date": "2026-12-11"},
     "ok": True, "check": empty},
    {"id": "H9", "pc": "loop: ED != '' and m.date > ED",
     "solve": "ED = '2026-12-09'", "args": {"end_date": "2026-12-09"},
     "ok": True, "check": empty},
    {"id": "H10", "pc": "every condition above False",
     "solve": "I = 'P001', T = 'incoming', SD = ED = '2026-12-10'",
     "args": {"product_id": "P001", "movement_type": "incoming",
              "start_date": "2026-12-10", "end_date": "2026-12-10"},
     "ok": True,
     "check": lambda t, r: t.assertEqual(r[0]["product_name"],
                                         "USB cable")},
]

# STK8 stock_valuation_report(products, C, G, Z) with one product
VALUE_BASE = {"category": "", "group_by": "product",
              "include_zero_stock": True}


def row_name(name):
    return lambda t, r: t.assertEqual([row["name"] for row in r["rows"]],
                                      [name])


def no_rows(t, r):
    t.assertEqual(r["rows"], [])
    t.assertEqual(r["total_value"], 0)


VALUE_PATHS = [
    {"id": "V1", "pc": "G not in (product, category, supplier)",
     "solve": "G = 'colour'", "args": {"group_by": "colour"}, "ok": False,
     "error": "group_by must"},
    {"id": "V2", "pc": "G valid, loop: not p.active",
     "solve": "removed product", "products": one(active=False), "ok": True,
     "check": no_rows},
    {"id": "V3", "pc": "p.active and C != '' and p.category != C",
     "solve": "C = 'Paper'", "args": {"category": "Paper"},
     "products": one(), "ok": True, "check": no_rows},
    {"id": "V4", "pc": "... and not Z and p.quantity == 0",
     "solve": "Z = False, quantity 0", "args": {"include_zero_stock": False},
     "products": one(quantity=0), "ok": True, "check": no_rows},
    {"id": "V5", "pc": "... included and G == 'product'",
     "solve": "G = 'product'", "products": one(), "ok": True,
     "check": row_name("P001 USB cable")},
    {"id": "V6", "pc": "... included and G == 'category'",
     "solve": "G = 'category'", "args": {"group_by": "category"},
     "products": one(), "ok": True, "check": row_name("Electronics")},
    {"id": "V7", "pc": "... G == 'supplier' and p.supplier != ''",
     "solve": "G = 'supplier', supplier 'S001'",
     "args": {"group_by": "supplier"}, "products": one(), "ok": True,
     "check": row_name("S001")},
    {"id": "V8", "pc": "... G == 'supplier' and p.supplier == ''",
     "solve": "G = 'supplier', supplier ''",
     "args": {"group_by": "supplier"}, "products": one(supplier=""),
     "ok": True, "check": row_name("No supplier")},
]


class TestSymbolicMovementHistory(SymbolicCase):
    def test_every_path(self):
        """10 paths: 5 errors, 4 loop filters, 1 entry kept."""
        self.run_paths(get_movement_history, HISTORY_BASE, HISTORY_PATHS,
                       with_movements=True)


class TestSymbolicValuationReport(SymbolicCase):
    def test_every_path(self):
        """8 paths: 1 error, 3 filters, 4 grouping branches."""
        self.run_paths(stock_valuation_report, VALUE_BASE, VALUE_PATHS,
                       with_movements=False)


if __name__ == "__main__":
    unittest.main()
