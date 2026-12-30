"""Equivalence partitioning tests for purchase_spending_report (SUP9)."""

import unittest

from stock_control.supplier_reports import purchase_spending_report


class TestPurchaseSpendingEquivalence(unittest.TestCase):

    def setUp(self):
        self.orders = [
            {"supplier_id": "S001", "status": "RECEIVED",
             "created": "2026-11-10", "total": 100.0},
            {"supplier_id": "S002", "status": "APPROVED",
             "created": "2026-11-20", "total": 250.5},
            {"supplier_id": "S001", "status": "PARTIAL",
             "created": "2026-12-05", "total": 50.0},
            {"supplier_id": "S001", "status": "PENDING",
             "created": "2026-12-06", "total": 900.0},
            {"supplier_id": "S002", "status": "CANCELLED",
             "created": "2026-12-07", "total": 800.0}
        ]

    # valid class: group by supplier
    def test_group_by_supplier(self):
        ok, report = purchase_spending_report(self.orders, "2026-11-01",
                                              "2026-12-31", "supplier")
        self.assertTrue(ok)
        self.assertEqual(report["total"], 400.5)
        self.assertEqual(report["groups"], {"S001": 150.0, "S002": 250.5})
        self.assertEqual(report["top"], "S002")

    # valid class: group by month
    def test_group_by_month(self):
        ok, report = purchase_spending_report(self.orders, "2026-11-01",
                                              "2026-12-31", "month")
        self.assertTrue(ok)
        self.assertEqual(report["groups"],
                         {"2026-11": 350.5, "2026-12": 50.0})
        self.assertEqual(report["top"], "2026-11")

    # valid class: some orders are outside the dates
    def test_orders_outside_dates(self):
        ok, report = purchase_spending_report(self.orders, "2026-11-15",
                                              "2026-11-30", "supplier")
        self.assertTrue(ok)
        self.assertEqual(report["total"], 250.5)
        self.assertEqual(report["groups"], {"S002": 250.5})

    # invalid class: unknown group by
    def test_wrong_group_by(self):
        ok, report = purchase_spending_report(self.orders, "2026-11-01",
                                              "2026-12-31", "product")
        self.assertFalse(ok)
        self.assertEqual(report, "Group by must be supplier or month")

    # invalid class: wrong date format
    def test_wrong_date_format(self):
        ok, report = purchase_spending_report(self.orders, "01/11/2026",
                                              "2026-12-31", "supplier")
        self.assertFalse(ok)
        self.assertEqual(report, "Dates must be YYYY-MM-DD")

    # invalid class: the start date is after the end date
    def test_start_after_end(self):
        ok, report = purchase_spending_report(self.orders, "2026-12-31",
                                              "2026-11-01", "supplier")
        self.assertFalse(ok)
        self.assertEqual(report, "Start date must be before end date")

    # invalid class: no orders in the period
    def test_no_spending(self):
        ok, report = purchase_spending_report(self.orders, "2026-01-01",
                                              "2026-01-31", "supplier")
        self.assertFalse(ok)
        self.assertEqual(report, "No spending in this period")


if __name__ == "__main__":
    unittest.main()
