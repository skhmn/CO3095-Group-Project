"""Boundary value analysis tests for create_purchase_order (SUP4)."""

import unittest

from stock_control.purchase_orders import create_purchase_order


class TestCreatePurchaseOrderBoundary(unittest.TestCase):

    def setUp(self):
        self.suppliers = [{"supplier_id": "S001", "active": True}]
        self.products = [
            {"product_id": "P001", "unit_price": 2.5, "active": True}
        ]

    # quantity, just below the boundary: 0 is invalid
    def test_quantity_0(self):
        items = [{"product_id": "P001", "quantity": 0}]
        ok, result = create_purchase_order([], self.suppliers, self.products,
                                           "S001", items)
        self.assertFalse(ok)
        self.assertEqual(result, "Quantity must be more than 0")

    # quantity, lower boundary: 1 is valid
    def test_quantity_1(self):
        items = [{"product_id": "P001", "quantity": 1}]
        ok, result = create_purchase_order([], self.suppliers, self.products,
                                           "S001", items)
        self.assertTrue(ok)
        self.assertEqual(result["total"], 2.5)

    # number of products, just below the boundary: 0 is invalid
    def test_0_products(self):
        ok, result = create_purchase_order([], self.suppliers, self.products,
                                           "S001", [])
        self.assertFalse(ok)
        self.assertEqual(result, "The order needs at least one product")


if __name__ == "__main__":
    unittest.main()
