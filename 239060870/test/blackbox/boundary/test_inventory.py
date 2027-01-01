"""Boundary value analysis tests for STK1 to STK3 (inventory.py).

Technique: black-box, specification-based. For each range [a, b] in the
specification the values a and b, just below and just above each, and a
random low, middle and high value are tested (Lecture 7). Only the
boundaries that the specification gives are used.

Tool: unittest (Python standard library).
"""

import unittest
from unittest.mock import patch

from stock_control.inventory import (add_product, search_stock, edit_product,
                                     MAX_NAME_LENGTH, MAX_CATEGORY_LENGTH)


class BoundaryTestCase(unittest.TestCase):

    def setUp(self):
        patcher = patch("stock_control.audit.log_event")
        patcher.start()
        self.addCleanup(patcher.stop)

    def add(self, **changes):
        args = {"name": "Item", "category": "General", "unit_price": 1.0,
                "quantity": 1, "reorder_level": 1, "supplier_id": ""}
        args.update(changes)
        return add_product([], **args)

    def check_table(self, field, table):
        """table is a list of (value, expected ok, description)."""
        for value, expected, description in table:
            with self.subTest(field=field, case=description):
                ok, _ = self.add(**{field: value})
                self.assertEqual(ok, expected)


class TestAddProductBoundaries(BoundaryTestCase):
    """STK1 add_product."""

    def test_name_length_1_to_50(self):
        """Valid range [1, 50] characters."""
        self.check_table("name", [
            ("", False, "0 below minimum"),
            ("A", True, "1 minimum"),
            ("AB", True, "2 just above minimum"),
            ("A" * 25, True, "25 random middle"),
            ("A" * 49, True, "49 just below maximum"),
            ("A" * MAX_NAME_LENGTH, True, "50 maximum"),
            ("A" * 51, False, "51 just above maximum"),
            ("A" * 80, False, "80 random high"),
        ])

    def test_category_length_1_to_30(self):
        """Valid range [1, 30] characters."""
        self.check_table("category", [
            ("", False, "0 below minimum"),
            ("C", True, "1 minimum"),
            ("CC", True, "2 just above minimum"),
            ("C" * 15, True, "15 random middle"),
            ("C" * 29, True, "29 just below maximum"),
            ("C" * MAX_CATEGORY_LENGTH, True, "30 maximum"),
            ("C" * 31, False, "31 just above maximum"),
            ("C" * 50, False, "50 random high"),
        ])

    def test_unit_price_from_0(self):
        """Valid range [0, no maximum]."""
        self.check_table("unit_price", [
            (-7.5, False, "random low"),
            (-0.01, False, "just below 0"),
            (0, True, "0 minimum"),
            (0.01, True, "just above 0"),
            (49.99, True, "random middle"),
            (100000, True, "random high"),
        ])

    def test_quantity_from_0(self):
        """Valid range [0, no maximum], whole numbers."""
        self.check_table("quantity", [
            (-20, False, "random low"),
            (-1, False, "just below 0"),
            (0, True, "0 minimum"),
            (1, True, "just above 0"),
            (500, True, "random middle"),
            (1000000, True, "random high"),
        ])

    def test_reorder_level_from_0(self):
        """Valid range [0, no maximum], whole numbers."""
        self.check_table("reorder_level", [
            (-1, False, "just below 0"),
            (0, True, "0 minimum"),
            (1, True, "just above 0"),
            (75, True, "random middle"),
        ])


class TestSearchStockBoundaries(BoundaryTestCase):
    """STK2 search_stock: keyword length [0, 50]."""

    def test_keyword_length(self):
        for length, expected in ((0, True), (1, True), (49, True),
                                 (50, True), (51, False), (75, False)):
            with self.subTest(length=length):
                ok, _ = search_stock([], keyword="k" * length)
                self.assertEqual(ok, expected)

    def test_low_stock_boundary(self):
        """Low stock means quantity <= reorder level (10)."""
        products = []
        for quantity in (9, 10, 11):
            add_product(products, f"Q{quantity}", "General", 1, quantity, 10)
        ok, results = search_stock(products, low_stock_only=True)
        self.assertEqual([p["quantity"] for p in results], [10, 9])


class TestEditProductBoundaries(BoundaryTestCase):
    """STK3 edit_product: the same limits as adding."""

    def setUp(self):
        super().setUp()
        self.products = []
        add_product(self.products, "Item", "General", 1, 1, 1)

    def test_name_length(self):
        for length, expected in ((0, False), (1, True), (50, True),
                                 (51, False)):
            with self.subTest(length=length):
                ok, _ = edit_product(self.products, "P001",
                                     {"name": "N" * length})
                self.assertEqual(ok, expected)


if __name__ == "__main__":
    unittest.main()
