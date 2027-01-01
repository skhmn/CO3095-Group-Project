"""Branch testing for purchase_spending_report (SUP9)."""

import unittest

from stock_control.supplier_reports import purchase_spending_report


class TestPurchaseSpendingBranch(unittest.TestCase):

    def setUp(self):
        self.orders = [
            {"supplier_id": "S001", "status": "APPROVED",
             "created": "2026-10-05", "total": 80.0},
            {"supplier_id": "S002", "status": "RECEIVED",
             "created": "2026-10-15", "total": 30.0},
            {"supplier_id": "S001", "status": "RECEIVED",
             "created": "2026-10-25", "total": 20.0},
            {"supplier_id": "S001", "status": "PENDING",
             "created": "2026-10-26", "total": 500.0},
            {"supplier_id": "S001", "status": "RECEIVED",
             "created": "2026-12-01", "total": 700.0}
        ]

    # branches: group by supplier -> True, new key -> True and False,
    # PENDING order -> True, order out of the dates -> True,
    # bigger than the top -> True and False
    def test_by_supplier(self):
        ok, report = purchase_spending_report(self.orders, "2026-10-01",
                                              "2026-10-31", "supplier")
        self.assertTrue(ok)
        self.assertEqual(report["groups"], {"S001": 100.0, "S002": 30.0})
        self.assertEqual(report["total"], 130.0)
        self.assertEqual(report["top"], "S001")

    # branch: group by supplier -> False (by month)
    def test_by_month(self):
        ok, report = purchase_spending_report(self.orders, "2026-10-01",
                                              "2026-12-31", "month")
        self.assertTrue(ok)
        self.assertEqual(report["groups"],
                         {"2026-10": 130.0, "2026-12": 700.0})
        self.assertEqual(report["top"], "2026-12")

    # branch: wrong group by -> True
    def test_wrong_group_by(self):
        ok, report = purchase_spending_report(self.orders, "2026-10-01",
                                              "2026-10-31", "year")
        self.assertFalse(ok)
        self.assertEqual(report, "Group by must be supplier or month")

    # branch: except ValueError
    def test_wrong_date(self):
        ok, report = purchase_spending_report(self.orders, "October",
                                              "2026-10-31", "supplier")
        self.assertFalse(ok)
        self.assertEqual(report, "Dates must be YYYY-MM-DD")

    # branch: start is after end -> True
    def test_start_after_end(self):
        ok, report = purchase_spending_report(self.orders, "2026-11-30",
                                              "2026-10-01", "supplier")
        self.assertFalse(ok)
        self.assertEqual(report, "Start date must be before end date")

    # branch: no groups -> True
    def test_no_groups(self):
        ok, report = purchase_spending_report([], "2026-10-01",
                                              "2026-10-31", "supplier")
        self.assertFalse(ok)
        self.assertEqual(report, "No spending in this period")


if __name__ == "__main__":
    unittest.main()
