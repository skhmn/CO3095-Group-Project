"""Branch testing for STK4 to STK9 (stock_movements.py and
stock_reports.py).

Technique: white-box. Every decision is made to go both True and False at
least once; each test names the decisions it forces.

Tools: unittest; branch coverage measured with coverage.py (--branch).
"""

import os
import shutil
import tempfile
import unittest
from datetime import date, timedelta

from stock_control import stock_movements as sm
from stock_control import stock_reports as sr

FUTURE = (date.today() + timedelta(days=1)).isoformat()


def item(pid, quantity=10, reorder=6, active=True, category="General",
         supplier=""):
    return {"product_id": pid, "name": f"Item {pid}", "category": category,
            "unit_price": 2.0, "quantity": quantity,
            "reorder_level": reorder, "supplier_id": supplier,
            "active": active}


def move(mid, pid, kind="incoming", when="2026-12-01", reference=""):
    return {"movement_id": mid, "product_id": pid, "type": kind,
            "date": when, "reference": reference}


class TestMovementHelperBranches(unittest.TestCase):

    def test_save_folder_true_and_false(self):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder)
        sm.save_movements([], os.path.join(folder, "d", "m.json"))
        cwd = os.getcwd()
        os.chdir(folder)
        self.addCleanup(os.chdir, cwd)
        sm.save_movements([], "m.json")
        self.assertEqual(sm.load_movements("m.json"), [])


class TestRecordIncomingBranches(unittest.TestCase):
    """STK4: each if True once; all False together; duplicate loop with a
    match on the 2nd movement and with no match."""

    def setUp(self):
        self.products = [item("P001"), item("P002")]
        self.movements = [move("M0001", "P002", reference="PO0001"),
                          move("M0002", "P001", reference="PO0001")]

    def incoming(self, pid="P001", qty=1, user="u", ref="", when=""):
        return sm.record_incoming(self.products, self.movements, pid, qty,
                                  user, ref, when)

    def test_each_if_true(self):
        for decision, kwargs in (("product None", {"pid": "P009"}),
                                 ("quantity error", {"qty": "x"}),
                                 ("no user", {"user": None}),
                                 ("reference too long",
                                  {"ref": "DN" + "9" * 19}),
                                 ("bad prefix", {"ref": "XX0001"}),
                                 ("not digits", {"ref": "PO00A1"}),
                                 ("duplicate", {"ref": "po0001"}),
                                 ("date error", {"when": FUTURE})):
            with self.subTest(decision=decision):
                self.assertFalse(self.incoming(**kwargs)[0])
        self.products[0]["quantity"] = sm.MAX_STOCK_LEVEL
        self.assertFalse(self.incoming()[0])              # over limit

    def test_all_false_with_and_without_reference(self):
        """Same reference on another product: duplicate check False."""
        self.assertTrue(self.incoming(pid="P002", ref="PO0002")[0])
        self.assertTrue(self.incoming(ref="")[0])


class TestRecordOutgoingBranches(unittest.TestCase):
    """STK5."""

    def setUp(self):
        self.products = [item("P001")]

    def outgoing(self, qty=1, reason="sale", user="u", note="", when=""):
        return sm.record_outgoing(self.products, [], "P001", qty, reason,
                                  user, note, when)

    def test_each_if_true(self):
        self.assertFalse(sm.record_outgoing(self.products, [], "P9", 1,
                                            "sale", "u")[0])
        for kwargs in ({"qty": 0}, {"reason": None}, {"reason": "expired"},
                       {"reason": "other", "note": "n" * 201},
                       {"user": ""}, {"when": "x"}, {"qty": 11}):
            with self.subTest(kwargs=kwargs):
                self.assertFalse(self.outgoing(**kwargs)[0])

    def test_sale_if_true_and_false(self):
        self.assertEqual(self.outgoing()[1]["type"], "outgoing")
        self.assertEqual(self.outgoing(reason="expired",
                                       note="old")[1]["type"], "expired")


class TestLowStockAlertBranches(unittest.TestCase):
    """STK6: each continue True and False, and all three severities."""

    def test_each_branch(self):
        self.assertFalse(sm.get_low_stock_alerts([], level=None)[0])
        products = [item("P1", quantity=0, supplier="S001"),
                    item("P2", quantity=3, supplier="S001"),
                    item("P3", quantity=5, supplier="S001"),
                    item("P4", quantity=0, active=False),
                    item("P5", quantity=0, category="Food"),
                    item("P6", quantity=0, supplier="S002"),
                    item("P7", quantity=99, supplier="S001")]
        ok, alerts = sm.get_low_stock_alerts(products, category="general",
                                             supplier_id="s001")
        self.assertEqual([a["product_id"] for a in alerts],
                         ["P1", "P2", "P3"])
        ok, alerts = sm.get_low_stock_alerts(products, level="critical")
        self.assertEqual([a["product_id"] for a in alerts], ["P2"])


class TestStockTakeBranches(unittest.TestCase):
    """STK9: validation ifs, both loops, difference == 0 True and False."""

    def setUp(self):
        self.products = [item("P001"), item("P002")]

    def test_each_if_true(self):
        for args in (({}, "u", "r"), ({"P001": 1}, None, "r"),
                     ({"P001": 1}, "u", None), ({"P001": 1}, "u", "r" * 201),
                     ({"P009": 1}, "u", "r"), ({"P001": True}, "u", "r"),
                     ({"P001": 1.0}, "u", "r"),
                     ({"P001": sm.MAX_STOCK_LEVEL + 1}, "u", "r")):
            with self.subTest(args=args):
                self.assertFalse(sm.record_stock_take(self.products, [],
                                                      *args)[0])
        self.assertFalse(sm.record_stock_take(self.products, [],
                                              {"P001": 1}, "u", "r",
                                              FUTURE)[0])

    def test_difference_zero_true_and_false(self):
        movements = []
        ok, summary = sm.record_stock_take(self.products, movements,
                                           {"P001": 10, "P002": 4}, "u", "r")
        self.assertEqual([s["difference"] for s in summary], [0, -6])
        self.assertEqual([m["product_id"] for m in movements], ["P002"])


class TestReportBranches(unittest.TestCase):
    """STK7 and STK8."""

    def setUp(self):
        self.products = [item("P001", supplier="S001"), item("P002")]
        self.movements = [move("M0001", "P001", "incoming", "2026-12-01"),
                          move("M0002", "P002", "damaged", "2026-12-05"),
                          move("M0003", "P001", "outgoing", "2026-12-09")]

    def ids(self, **kwargs):
        ok, rows = sr.get_movement_history(self.products, self.movements,
                                           **kwargs)
        self.assertTrue(ok)
        return [r["movement_id"] for r in rows]

    def test_history_validation_ifs(self):
        for kwargs in ({"product_id": "X"}, {"movement_type": "X"},
                       {"start_date": "X"}, {"end_date": "X"},
                       {"start_date": "2026-12-09",
                        "end_date": "2026-12-08"}):
            with self.subTest(kwargs=kwargs):
                self.assertFalse(sr.get_movement_history(
                    self.products, self.movements, **kwargs)[0])

    def test_history_each_filter_true_and_false(self):
        self.assertEqual(self.ids(product_id="P001"), ["M0003", "M0001"])
        self.assertEqual(self.ids(movement_type="damaged"), ["M0002"])
        self.assertEqual(self.ids(start_date="2026-12-05"),
                         ["M0003", "M0002"])
        self.assertEqual(self.ids(end_date="2026-12-05"),
                         ["M0002", "M0001"])
        self.assertEqual(self.ids(start_date="2026-12-05",
                                  end_date="2026-12-05"), ["M0002"])

    def test_valuation_each_branch(self):
        self.assertFalse(sr.stock_valuation_report([], group_by=None)[0])
        products = self.products + [item("P3", active=False),
                                    item("P4", category="Food"),
                                    item("P5", quantity=0)]
        for group, rows in (("product", 2), ("category", 1),
                            ("supplier", 2)):
            with self.subTest(group=group):
                ok, report = sr.stock_valuation_report(
                    products, "general", group, False)
                self.assertEqual(len(report["rows"]), rows)
        ok, report = sr.stock_valuation_report(products, group_by="category")
        self.assertEqual([r["name"] for r in report["rows"]],
                         ["General", "Food"])


if __name__ == "__main__":
    unittest.main()
