"""Branch testing for reorder_suggestions (SUP5)."""

import unittest

from stock_control.purchase_orders import reorder_suggestions


class TestReorderSuggestionsBranch(unittest.TestCase):

    def setUp(self):
        self.suppliers = [
            {"supplier_id": "S001", "active": True},
            {"supplier_id": "S002", "active": False}
        ]

    def product(self, product_id, quantity, supplier_id):
        return {"product_id": product_id, "name": "Rice",
                "quantity": quantity, "reorder_level": 10,
                "supplier_id": supplier_id, "active": True}

    # branch: product is not active -> True (skipped)
    def test_product_not_active(self):
        product = self.product("P001", 0, "S001")
        product["active"] = False
        result = reorder_suggestions([product], self.suppliers, [])
        self.assertEqual(result, [])

    # branch: product is not low on stock -> True (skipped)
    def test_enough_stock(self):
        products = [self.product("P001", 30, "S001")]
        result = reorder_suggestions(products, self.suppliers, [])
        self.assertEqual(result, [])

    # branches: order status -> True and False, same product -> True and False
    def test_pending_units(self):
        products = [self.product("P001", 2, "S001")]
        orders = [
            {"status": "APPROVED", "items": [
                {"product_id": "P001", "quantity": 5},
                {"product_id": "P002", "quantity": 7}]},
            {"status": "CANCELLED", "items": [
                {"product_id": "P001", "quantity": 9}]}
        ]
        result = reorder_suggestions(products, self.suppliers, orders)
        self.assertEqual(result[0]["pending"], 5)
        self.assertEqual(result[0]["suggested"], 13)

    # branch: suggested is 0 or less -> True (skipped)
    def test_already_ordered(self):
        products = [self.product("P001", 2, "S001")]
        orders = [{"status": "PENDING", "items": [
            {"product_id": "P001", "quantity": 40}]}]
        result = reorder_suggestions(products, self.suppliers, orders)
        self.assertEqual(result, [])

    # branches: supplier is None and not active -> True and False
    def test_supplier_notes(self):
        products = [self.product("P001", 3, "S050"),
                    self.product("P002", 3, "S002"),
                    self.product("P003", 3, "S001")]
        result = reorder_suggestions(products, self.suppliers, [])
        self.assertEqual(result[0]["note"], "No supplier")
        self.assertEqual(result[1]["note"], "Supplier inactive")
        self.assertEqual(result[2]["note"], "")

    # branches: HIGH, MEDIUM and LOW, the list is sorted by urgency
    def test_urgency(self):
        products = [self.product("P001", 8, "S001"),
                    self.product("P002", 3, "S001"),
                    self.product("P003", 0, "S001")]
        result = reorder_suggestions(products, self.suppliers, [])
        self.assertEqual(result[0]["urgency"], "HIGH")
        self.assertEqual(result[1]["urgency"], "MEDIUM")
        self.assertEqual(result[2]["urgency"], "LOW")


if __name__ == "__main__":
    unittest.main()
