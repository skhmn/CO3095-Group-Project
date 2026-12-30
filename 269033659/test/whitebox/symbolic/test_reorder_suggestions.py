"""Symbolic execution tests for reorder_suggestions (SUP5).

Symbols: A = product is active, C = quantity, NR = reorder level,
P = pending units, S = suggested units = NR * 2 - (C + P),
PR = supplier in the list, PA = supplier is active
The loops run once, with one product, one supplier and one order.
"""

import unittest

from stock_control.purchase_orders import reorder_suggestions


class TestReorderSuggestionsSymbolic(unittest.TestCase):

    # NR is always 10
    def suggest(self, active, quantity, pending, supplier_id, sup_active):
        products = [
            {"product_id": "P001", "name": "Rice", "quantity": quantity,
             "reorder_level": 10, "supplier_id": supplier_id,
             "active": active}
        ]
        suppliers = [{"supplier_id": "S001", "active": sup_active}]
        orders = [{"status": "PENDING", "items": [
            {"product_id": "P001", "quantity": pending}]}]
        return reorder_suggestions(products, suppliers, orders)

    # P1: A is False, skipped
    def test_path_1(self):
        result = self.suggest(False, 0, 0, "S001", True)
        self.assertEqual(result, [])

    # P2: A is True and C > NR, skipped
    def test_path_2(self):
        result = self.suggest(True, 25, 0, "S001", True)
        self.assertEqual(result, [])

    # P3: conditions before are False and S <= 0, skipped
    def test_path_3(self):
        result = self.suggest(True, 0, 30, "S001", True)
        self.assertEqual(result, [])

    # P4: S > 0 and PR is False and C == 0
    def test_path_4(self):
        result = self.suggest(True, 0, 5, "S002", True)
        self.assertEqual(result[0]["note"], "No supplier")
        self.assertEqual(result[0]["urgency"], "HIGH")
        self.assertEqual(result[0]["suggested"], 15)

    # P5: S > 0 and PR is True and PA is False and 0 < C < NR / 2
    def test_path_5(self):
        result = self.suggest(True, 3, 5, "S001", False)
        self.assertEqual(result[0]["note"], "Supplier inactive")
        self.assertEqual(result[0]["urgency"], "MEDIUM")

    # P6: S > 0 and PR is True and PA is True and C >= NR / 2
    def test_path_6(self):
        result = self.suggest(True, 8, 5, "S001", True)
        self.assertEqual(result[0]["note"], "")
        self.assertEqual(result[0]["urgency"], "LOW")


if __name__ == "__main__":
    unittest.main()
