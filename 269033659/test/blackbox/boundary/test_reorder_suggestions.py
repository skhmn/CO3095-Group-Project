"""Boundary value analysis tests for reorder_suggestions (SUP5)."""

import unittest

from stock_control.purchase_orders import reorder_suggestions


class TestReorderSuggestionsBoundary(unittest.TestCase):

    def suggest(self, quantity):
        suppliers = [{"supplier_id": "S001", "active": True}]
        products = [
            {"product_id": "P001", "name": "Rice", "quantity": quantity,
             "reorder_level": 10, "supplier_id": "S001", "active": True}
        ]
        return reorder_suggestions(products, suppliers, [])

    # stock, lower boundary: 0 units is HIGH
    def test_quantity_0(self):
        result = self.suggest(0)
        self.assertEqual(result[0]["urgency"], "HIGH")
        self.assertEqual(result[0]["suggested"], 20)

    # stock, just above 0: 1 unit is MEDIUM
    def test_quantity_1(self):
        result = self.suggest(1)
        self.assertEqual(result[0]["urgency"], "MEDIUM")

    # half of the reorder level, just below: 4 units is MEDIUM
    def test_quantity_4(self):
        result = self.suggest(4)
        self.assertEqual(result[0]["urgency"], "MEDIUM")

    # half of the reorder level, on the boundary: 5 units is LOW
    def test_quantity_5(self):
        result = self.suggest(5)
        self.assertEqual(result[0]["urgency"], "LOW")

    # reorder level, on the boundary: 10 units is still suggested
    def test_quantity_10(self):
        result = self.suggest(10)
        self.assertEqual(result[0]["urgency"], "LOW")
        self.assertEqual(result[0]["suggested"], 10)

    # reorder level, just above: 11 units is not suggested
    def test_quantity_11(self):
        result = self.suggest(11)
        self.assertEqual(result, [])


if __name__ == "__main__":
    unittest.main()
