"""Symbolic execution tests for purchase_spending_report (SUP9).

Symbols: AG = group by, FI = start date, FF = end date,
E = order status, FP = order date
The loop runs once, with one order in the list.
"""

import unittest

from stock_control.supplier_reports import purchase_spending_report


class TestPurchaseSpendingSymbolic(unittest.TestCase):

    # FP is always 2026-12-10
    def report(self, status, start_date, end_date, group_by):
        orders = [{"supplier_id": "S001", "status": status,
                   "created": "2026-12-10", "total": 60.0}]
        return purchase_spending_report(orders, start_date, end_date,
                                        group_by)

    # P1: AG is not supplier or month
    def test_path_1(self):
        ok, result = self.report("PENDING", "", "", "day")
        self.assertFalse(ok)
        self.assertEqual(result, "Group by must be supplier or month")

    # P2: AG is correct and FI or FF is not a date
    def test_path_2(self):
        ok, result = self.report("PENDING", "", "", "supplier")
        self.assertFalse(ok)
        self.assertEqual(result, "Dates must be YYYY-MM-DD")

    # P3: conditions before are False and FI > FF
    def test_path_3(self):
        ok, result = self.report("PENDING", "2026-12-20", "2026-12-15",
                                 "supplier")
        self.assertFalse(ok)
        self.assertEqual(result, "Start date must be before end date")

    # P4: conditions before are False and E is PENDING or CANCELLED
    def test_path_4(self):
        ok, result = self.report("PENDING", "2026-12-15", "2026-12-20",
                                 "supplier")
        self.assertFalse(ok)
        self.assertEqual(result, "No spending in this period")

    # P5: conditions before are False and (FP < FI or FP > FF)
    def test_path_5(self):
        ok, result = self.report("RECEIVED", "2026-12-15", "2026-12-20",
                                 "supplier")
        self.assertFalse(ok)
        self.assertEqual(result, "No spending in this period")

    # P6: conditions before are False and AG == supplier
    def test_path_6(self):
        ok, result = self.report("RECEIVED", "2026-12-01", "2026-12-20",
                                 "supplier")
        self.assertTrue(ok)
        self.assertEqual(result["groups"], {"S001": 60.0})

    # P7: conditions before are False and AG == month
    def test_path_7(self):
        ok, result = self.report("RECEIVED", "2026-12-01", "2026-12-20",
                                 "month")
        self.assertTrue(ok)
        self.assertEqual(result["groups"], {"2026-12": 60.0})


if __name__ == "__main__":
    unittest.main()
