"""Loop testing for STK1 to STK9.

Technique: white-box (Lecture 8). Every "for" loop in the code is tested
with the loop skipped (0 passes), 1 pass, 2 passes and many passes. Loops
that stop early with "return" are also tested with the item they look for
in the first, middle and last position - an early return placed in the
wrong spot (for example a "return False" indented inside the loop) only
shows up when the match is not the first item.

Tool: unittest.
"""

import unittest
from unittest.mock import patch

from stock_control import inventory as inv
from stock_control import stock_movements as sm
from stock_control import stock_reports as sr


def item(pid, name=None, active=True, quantity=10, reorder=5,
         category="General", supplier=""):
    return {"product_id": pid, "name": name or f"Item {pid}",
            "category": category, "unit_price": 1.0, "quantity": quantity,
            "reorder_level": reorder, "supplier_id": supplier,
            "active": active}


def many(count, **kwargs):
    return [item(f"P{i:03d}", **kwargs) for i in range(1, count + 1)]


PASSES = (0, 1, 2, 10)


class LoopCase(unittest.TestCase):

    def setUp(self):
        patcher = patch("stock_control.audit.log_event")
        patcher.start()
        self.addCleanup(patcher.stop)


class TestSearchLoops(LoopCase):
    """Loops that look for one item and return early."""

    def test_find_product_position(self):
        """_find_product: match at first, middle and last; no match."""
        products = many(10)
        for position in (0, 4, 9):
            with self.subTest(position=position):
                pid = products[position]["product_id"]
                self.assertIs(inv._find_product(products, pid),
                              products[position])
        for count in PASSES:
            with self.subTest(passes=count):
                self.assertIsNone(inv._find_product(many(count), "P999"))

    def test_name_taken_position(self):
        """_name_taken: the duplicate name first, in the middle and last.
        This catches a 'return False' indented inside the loop."""
        products = many(10)
        for position in (0, 4, 9):
            with self.subTest(position=position):
                name = products[position]["name"]
                self.assertTrue(inv._name_taken(products, name))
        for count in PASSES:
            with self.subTest(passes=count):
                self.assertFalse(inv._name_taken(many(count), "Nope"))

    def test_add_product_duplicate_last_in_list(self):
        """add_product must reject a name used by the last of 10 products."""
        products = many(10)
        ok, _ = inv.add_product(products, "Item P010", "C", 1, 1, 1)
        self.assertFalse(ok)

    def test_duplicate_reference_position(self):
        """record_incoming: the earlier movement with the same reference is
        first, in the middle and last of 10 movements."""
        for position in (0, 4, 9):
            with self.subTest(position=position):
                movements = [{"movement_id": f"M{i:04d}",
                              "product_id": "P001",
                              "reference": f"PO{i:04d}"} for i in range(10)]
                reference = movements[position]["reference"]
                ok, _ = sm.record_incoming([item("P001")], movements, "P001",
                                           1, "u", reference)
                self.assertFalse(ok)


class TestCountingLoops(LoopCase):
    """Loops that go through every item."""

    def test_search_stock_passes(self):
        for count in PASSES:
            with self.subTest(passes=count):
                ok, results = inv.search_stock(many(count))
                self.assertEqual(len(results), count)

    def test_low_stock_alerts_passes(self):
        for count in PASSES:
            with self.subTest(passes=count):
                ok, alerts = sm.get_low_stock_alerts(many(count, quantity=0))
                self.assertEqual(len(alerts), count)

    def test_history_passes(self):
        for count in PASSES:
            with self.subTest(passes=count):
                movements = [{"movement_id": f"M{i:04d}",
                              "product_id": "P001", "type": "incoming",
                              "date": "2026-12-01"} for i in range(count)]
                ok, rows = sr.get_movement_history([item("P001")],
                                                   movements)
                self.assertEqual(len(rows), count)

    def test_valuation_passes(self):
        """Both loops: products (grouping) and rows (rounding)."""
        for count in PASSES:
            with self.subTest(passes=count):
                ok, report = sr.stock_valuation_report(many(count))
                self.assertEqual(len(report["rows"]), count)
                self.assertEqual(report["total_value"], 10.0 * count)


class TestEditProductLoops(LoopCase):
    """edit_product has two loops over the changes."""

    def test_changes_passes(self):
        fields = [("unit_price", 2), ("reorder_level", 3),
                  ("category", "IT"), ("supplier_id", "S001"),
                  ("name", "New")]
        for count in (1, 2, 5):
            with self.subTest(passes=count):
                products = [item("P001")]
                ok, product = inv.edit_product(products, "P001",
                                               dict(fields[:count]))
                self.assertTrue(ok)


class TestStockTakeLoops(LoopCase):
    """record_stock_take: the checking loop and the adjusting loop."""

    def test_counts_passes(self):
        for count in (1, 2, 10):
            with self.subTest(passes=count):
                products = many(count)
                movements = []
                counts = {p["product_id"]: 3 for p in products}
                ok, summary = sm.record_stock_take(products, movements,
                                                   counts, "u", "r")
                self.assertEqual(len(summary), count)
                self.assertEqual(len(movements), count)


if __name__ == "__main__":
    unittest.main()
