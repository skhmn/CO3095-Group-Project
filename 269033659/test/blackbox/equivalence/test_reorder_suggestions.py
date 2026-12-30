"""Equivalence partitioning tests for reorder_suggestions (SUP5)."""

import unittest

from stock_control.purchase_orders import reorder_suggestions


class TestReorderSuggestionsEquivalence(unittest.TestCase):

    def setUp(self):
        self.suppliers = [
            {"supplier_id": "S001", "active": True},
            {"supplier_id": "S002", "active": False}
        ]
        self.product = {
            "product_id": "P001", "name": "Mouse", "quantity": 2,
            "reorder_level": 10, "supplier_id": "S001", "active": True
        }
        self.orders = []

    def suggest(self):
        return reorder_suggestions([self.product], self.suppliers,
                                   self.orders)

    def add_order(self, status, quantity):
        self.orders.append({
            "status": status,
            "items": [{"product_id": "P001", "quantity": quantity}]
        })

    # class: enough stock, no suggestion
    def test_enough_stock(self):
        self.product["quantity"] = 50
        self.assertEqual(self.suggest(), [])

    # class: removed product, no suggestion
    def test_removed_product(self):
        self.product["active"] = False
        self.assertEqual(self.suggest(), [])

    # class: no units left, high urgency
    def test_high_urgency(self):
        self.product["quantity"] = 0
        result = self.suggest()
        self.assertEqual(result[0]["urgency"], "HIGH")
        self.assertEqual(result[0]["suggested"], 20)

    # class: less than half of the reorder level, medium urgency
    def test_medium_urgency(self):
        result = self.suggest()
        self.assertEqual(result[0]["urgency"], "MEDIUM")
        self.assertEqual(result[0]["suggested"], 18)

    # class: more than half of the reorder level, low urgency
    def test_low_urgency(self):
        self.product["quantity"] = 8
        result = self.suggest()
        self.assertEqual(result[0]["urgency"], "LOW")
        self.assertEqual(result[0]["suggested"], 12)

    # class: some units are already ordered
    def test_pending_order(self):
        self.add_order("PENDING", 5)
        result = self.suggest()
        self.assertEqual(result[0]["pending"], 5)
        self.assertEqual(result[0]["suggested"], 13)

    # class: the orders already cover everything
    def test_covered_by_orders(self):
        self.add_order("APPROVED", 30)
        self.assertEqual(self.suggest(), [])

    # class: cancelled orders do not count
    def test_cancelled_order(self):
        self.add_order("CANCELLED", 5)
        result = self.suggest()
        self.assertEqual(result[0]["pending"], 0)

    # class: product without supplier
    def test_no_supplier(self):
        self.product["supplier_id"] = ""
        result = self.suggest()
        self.assertEqual(result[0]["note"], "No supplier")

    # class: inactive supplier
    def test_inactive_supplier(self):
        self.product["supplier_id"] = "S002"
        result = self.suggest()
        self.assertEqual(result[0]["note"], "Supplier inactive")


if __name__ == "__main__":
    unittest.main()
