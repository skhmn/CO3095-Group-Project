"""Statement testing for STK4 to STK9 (stock_movements.py and
stock_reports.py).

Technique: white-box. Every statement of every function is run at least
once: each error return and each success path.

Tools: unittest; statement coverage measured with coverage.py.
"""

import os
import shutil
import tempfile
import unittest
from datetime import date, timedelta

from stock_control import stock_movements as sm
from stock_control import stock_reports as sr

FUTURE = (date.today() + timedelta(days=1)).isoformat()


def item(pid, quantity=10, reorder=5, active=True, category="General",
         supplier=""):
    return {"product_id": pid, "name": f"Item {pid}", "category": category,
            "unit_price": 2.0, "quantity": quantity,
            "reorder_level": reorder, "supplier_id": supplier,
            "active": active}


class TestMovementFileAndHelpers(unittest.TestCase):

    def test_load_and_save(self):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder)
        path = os.path.join(folder, "data", "movements.json")
        self.assertEqual(sm.load_movements(path), [])
        sm.save_movements([{"movement_id": "M0001"}], path)
        self.assertEqual(sm.load_movements(path), [{"movement_id": "M0001"}])


class TestRecordIncomingStatements(unittest.TestCase):
    """STK4: every return False plus the success path."""

    def test_every_statement(self):
        products = [item("P001")]
        movements = [{"movement_id": "M0001", "product_id": "P001",
                      "reference": "PO0001"}]
        errors = [("P009", 1, "u", "", ""), ("P001", 0, "u", "", ""),
                  ("P001", 1, "", "", ""), ("P001", 1, "u", "PO" + "1" * 19,
                                            ""),
                  ("P001", 1, "u", "XX1", ""), ("P001", 1, "u", "PO0001", ""),
                  ("P001", 1, "u", "", "bad"), ("P001", 100000, "u", "", "")]
        products[0]["quantity"] = 999999
        for args in errors:
            with self.subTest(args=args):
                self.assertFalse(sm.record_incoming(products, movements,
                                                    *args)[0])
        products[0]["quantity"] = 10
        ok, movement = sm.record_incoming(products, movements, "P001", 5,
                                          "u", "PO0002")
        self.assertTrue(ok)
        self.assertEqual(products[0]["quantity"], 15)


class TestRecordOutgoingStatements(unittest.TestCase):
    """STK5."""

    def test_every_statement(self):
        products = [item("P001")]
        errors = [("P009", 1, "sale", "u", ""), ("P001", 0, "sale", "u", ""),
                  ("P001", 1, "lost", "u", ""), ("P001", 1, "other", "u", ""),
                  ("P001", 1, "other", "u", "n" * 201),
                  ("P001", 1, "sale", "", ""),
                  ("P001", 11, "sale", "u", "")]
        for args in errors:
            with self.subTest(args=args):
                self.assertFalse(sm.record_outgoing(products, [], *args)[0])
        self.assertFalse(sm.record_outgoing(products, [], "P001", 1, "sale",
                                            "u", "", FUTURE)[0])
        ok, sale = sm.record_outgoing(products, [], "P001", 1, "sale", "u")
        self.assertEqual(sale["type"], "outgoing")
        ok, write_off = sm.record_outgoing(products, [], "P001", 1,
                                           "damaged", "u", "cracked")
        self.assertEqual(write_off["type"], "damaged")


class TestLowStockAlertStatements(unittest.TestCase):
    """STK6: one product per 'continue' and per severity."""

    def test_every_statement(self):
        self.assertFalse(sm.get_low_stock_alerts([], level="x")[0])
        products = [item("P1", quantity=0, supplier="S001"),
                    item("P2", quantity=2, supplier="S001"),
                    item("P3", quantity=4, supplier="S001"),
                    item("P4", active=False, quantity=0, supplier="S001"),
                    item("P5", quantity=0, category="Food",
                         supplier="S001"),
                    item("P6", quantity=0, supplier="S002"),
                    item("P7", quantity=50, supplier="S001")]
        ok, alerts = sm.get_low_stock_alerts(products, "general", "s001")
        self.assertEqual([a["severity"] for a in alerts],
                         ["out", "critical", "low"])
        ok, alerts = sm.get_low_stock_alerts(products, "general", "s001",
                                             "out")
        self.assertEqual(len(alerts), 1)


class TestStockTakeStatements(unittest.TestCase):
    """STK9."""

    def test_every_statement(self):
        products = [item("P001"), item("P002")]
        errors = [({}, "u", "r", ""), ({"P001": 1}, "", "r", ""),
                  ({"P001": 1}, "u", "", ""), ({"P001": 1}, "u", "r" * 201,
                                               ""),
                  ({"P001": 1}, "u", "r", "bad"), ({"P009": 1}, "u", "r", ""),
                  ({"P001": -1}, "u", "r", "")]
        for args in errors:
            with self.subTest(args=args):
                self.assertFalse(sm.record_stock_take(products, [],
                                                      *args)[0])
        movements = []
        ok, summary = sm.record_stock_take(products, movements,
                                           {"P001": 10, "P002": 7}, "u", "r")
        self.assertTrue(ok)
        self.assertEqual(len(movements), 1)


class TestReportStatements(unittest.TestCase):
    """STK7 and STK8."""

    def setUp(self):
        self.products = [item("P001", supplier="S001"),
                         item("P002", quantity=0)]
        self.movements = [
            {"movement_id": "M0001", "product_id": "P001",
             "type": "incoming", "date": "2026-12-01"},
            {"movement_id": "M0002", "product_id": "P002",
             "type": "damaged", "date": "2026-12-05"},
            {"movement_id": "M0003", "product_id": "P001",
             "type": "outgoing", "date": "2026-12-10"},
            {"movement_id": "M0004", "product_id": "P009",
             "type": "incoming", "date": "2026-12-03"}]

    def test_history_every_statement(self):
        h = sr.get_movement_history
        for kwargs in ({"product_id": "P9"}, {"movement_type": "x"},
                       {"start_date": "x"}, {"end_date": "x"},
                       {"start_date": "2026-12-10",
                        "end_date": "2026-12-01"}):
            with self.subTest(kwargs=kwargs):
                self.assertFalse(h(self.products, self.movements,
                                   **kwargs)[0])
        ok, rows = h(self.products, self.movements, "P001", "incoming",
                     "2026-12-01", "2026-12-02")
        self.assertEqual([r["movement_id"] for r in rows], ["M0001"])
        ok, rows = h(self.products, self.movements, start_date="2026-12-02",
                     end_date="2026-12-09")
        self.assertEqual([r["product_name"] for r in rows],
                         ["Item P002", "Unknown"])

    def test_valuation_every_statement(self):
        v = sr.stock_valuation_report
        self.assertFalse(v(self.products, group_by="x")[0])
        removed = item("P003", active=False)
        food = item("P004", category="Food")
        no_supplier = item("P005", quantity=1)
        products = self.products + [removed, food, no_supplier]
        for group in ("product", "category", "supplier"):
            with self.subTest(group=group):
                ok, report = v(products, "general", group, False)
                self.assertTrue(ok)
                self.assertEqual(report["total_value"], 22.0)


if __name__ == "__main__":
    unittest.main()
