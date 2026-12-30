"""Boundary value analysis tests for purchase_spending_report (SUP9)."""

import unittest

from stock_control.supplier_reports import purchase_spending_report


class TestPurchaseSpendingBoundary(unittest.TestCase):

    def report(self, start_date, end_date):
        orders = [{"supplier_id": "S001", "status": "RECEIVED",
                   "created": "2026-12-10", "total": 100.0}]
        return purchase_spending_report(orders, start_date, end_date,
                                        "supplier")

    # start date, on the boundary: same day as the order, it is counted
    def test_start_same_day(self):
        ok, report = self.report("2026-12-10", "2026-12-31")
        self.assertTrue(ok)
        self.assertEqual(report["total"], 100)

    # start date, just above: one day after the order, it is not counted
    def test_start_one_day_after(self):
        ok, report = self.report("2026-12-11", "2026-12-31")
        self.assertFalse(ok)
        self.assertEqual(report, "No spending in this period")

    # end date, on the boundary: same day as the order, it is counted
    def test_end_same_day(self):
        ok, report = self.report("2026-12-01", "2026-12-10")
        self.assertTrue(ok)
        self.assertEqual(report["total"], 100)

    # end date, just below: one day before the order, it is not counted
    def test_end_one_day_before(self):
        ok, report = self.report("2026-12-01", "2026-12-09")
        self.assertFalse(ok)
        self.assertEqual(report, "No spending in this period")

    # range, on the boundary: start and end on the same day is valid
    def test_range_one_day(self):
        ok, report = self.report("2026-12-10", "2026-12-10")
        self.assertTrue(ok)
        self.assertEqual(report["total"], 100)

    # range, just above: start one day after the end is invalid
    def test_range_start_after_end(self):
        ok, report = self.report("2026-12-11", "2026-12-10")
        self.assertFalse(ok)
        self.assertEqual(report, "Start date must be before end date")


if __name__ == "__main__":
    unittest.main()
