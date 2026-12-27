"""Equivalence partitioning tests for create_purchase_order (SUP4)."""

import unittest

from stock_control.purchase_orders import create_purchase_order


class TestCreatePurchaseOrderEquivalence(unittest.TestCase):

    def setUp(self):
        self.orders = []
        self.suppliers = [
            {"supplier_id": "S001", "active": True},
            {"supplier_id": "S002", "active": False}
        ]
        self.products = [
            {"product_id": "P001", "unit_price": 5.0, "active": True},
            {"product_id": "P002", "unit_price": 20.0, "active": True},
            {"product_id": "P003", "unit_price": 8.0, "active": False}
        ]

    def create(self, supplier_id, items):
        return create_purchase_order(self.orders, self.suppliers,
                                     self.products, supplier_id, items)

    # valid class: active supplier and correct products
    def test_valid_order(self):
        ok, result = self.create("S001", [
            {"product_id": "P001", "quantity": 10},
            {"product_id": "P002", "quantity": 3}
        ])
        self.assertTrue(ok)
        self.assertEqual(result["order_id"], "PO001")
        self.assertEqual(result["total"], 110.0)
        self.assertEqual(result["status"], "PENDING")

    # invalid class: the supplier does not exist
    def test_supplier_not_found(self):
        ok, result = self.create("S999",
                                 [{"product_id": "P001", "quantity": 1}])
        self.assertFalse(ok)
        self.assertEqual(result, "Supplier not found")

    # invalid class: inactive supplier
    def test_inactive_supplier(self):
        ok, result = self.create("S002",
                                 [{"product_id": "P001", "quantity": 1}])
        self.assertFalse(ok)
        self.assertEqual(result, "Supplier is not active")

    # invalid class: order without products
    def test_no_items(self):
        ok, result = self.create("S001", [])
        self.assertFalse(ok)
        self.assertEqual(result, "The order needs at least one product")

    # invalid class: the product does not exist
    def test_product_not_found(self):
        ok, result = self.create("S001",
                                 [{"product_id": "P999", "quantity": 1}])
        self.assertFalse(ok)
        self.assertEqual(result, "Product not found: P999")

    # invalid class: removed product
    def test_removed_product(self):
        ok, result = self.create("S001",
                                 [{"product_id": "P003", "quantity": 1}])
        self.assertFalse(ok)
        self.assertEqual(result, "Product not found: P003")

    # invalid class: same product twice
    def test_repeated_product(self):
        ok, result = self.create("S001", [
            {"product_id": "P001", "quantity": 1},
            {"product_id": "P001", "quantity": 2}
        ])
        self.assertFalse(ok)
        self.assertEqual(result, "Product repeated in the order: P001")

    # invalid class: quantity below 1
    def test_wrong_quantity(self):
        ok, result = self.create("S001",
                                 [{"product_id": "P001", "quantity": -5}])
        self.assertFalse(ok)
        self.assertEqual(result, "Quantity must be more than 0")


if __name__ == "__main__":
    unittest.main()
