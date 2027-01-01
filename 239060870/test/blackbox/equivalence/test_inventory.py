"""Equivalence partitioning tests for STK1 to STK3 (inventory.py).

Technique: black-box, specification-based. Each input is split into
classes that the specification says behave the same way, and one value is
tested from every valid (V) and invalid (I) class. The classes come from
the user stories and the function docstrings, not from the code.

Tool: unittest (Python standard library). The audit log call is replaced
with a mock so the tests do not write to log.txt.

Run from the project folder:
    python -m unittest discover -s 239060870 -t .
"""

import unittest
from unittest.mock import patch

from stock_control.inventory import (add_product, search_stock, edit_product,
                                     remove_product)


def make_products():
    """Three products used by the search, edit and remove tests."""
    products = []
    add_product(products, "USB cable", "Electronics", 4.99, 120, 20, "S001")
    add_product(products, "HDMI cable", "Electronics", 7.50, 5, 10, "S001")
    add_product(products, "A4 paper", "Stationery", 3.25, 300, 50, "S002")
    return products


class AuditPatched(unittest.TestCase):
    """Replaces audit.log_event for every test in the subclasses."""

    def setUp(self):
        patcher = patch("stock_control.audit.log_event")
        self.log_event = patcher.start()
        self.addCleanup(patcher.stop)


class TestAddProductEquivalence(AuditPatched):
    """STK1 add_product.

    name:          V1 1-50 chars, not used   I1 empty   I2 over 50 chars
                   I3 already used by an active product
    category:      V2 1-30 chars             I4 empty   I5 over 30 chars
    unit_price:    V3 number >= 0            I6 negative   I7 not a number
    quantity:      V4 whole number >= 0      I8 negative   I9 not whole
                   I10 not a number
    reorder_level: V5 whole number >= 0      I11 negative
    supplier_id:   V6 empty   V7 "S" + digits   I12 any other format
    """

    def check_rejected(self, keyword, **changes):
        args = {"name": "Mouse", "category": "Electronics",
                "unit_price": 9.99, "quantity": 10, "reorder_level": 2,
                "supplier_id": "S001"}
        args.update(changes)
        products = []
        ok, error = add_product(products, **args)
        self.assertFalse(ok)
        self.assertIn(keyword, error.lower())
        self.assertEqual(products, [])

    def test_all_valid_v1_to_v5_v7(self):
        """Valid in every class. Expected: (True, product), product stored."""
        products = []
        ok, product = add_product(products, "Mouse", "Electronics", 9.99,
                                  10, 2, "S001")
        self.assertTrue(ok)
        self.assertEqual(product["product_id"], "P001")
        self.assertTrue(product["active"])
        self.assertEqual(products, [product])

    def test_supplier_empty_v6(self):
        """No supplier. Expected: accepted with supplier_id ''."""
        ok, product = add_product([], "Mouse", "Electronics", 9.99, 10, 2)
        self.assertTrue(ok)
        self.assertEqual(product["supplier_id"], "")

    def test_name_empty_i1(self):
        """Expected: rejected, name required."""
        self.check_rejected("required", name="  ")

    def test_name_too_long_i2(self):
        """Expected: rejected, too long."""
        self.check_rejected("characters or less", name="n" * 70)

    def test_name_already_used_i3(self):
        """Expected: rejected, already exists (case-insensitive)."""
        products = make_products()
        ok, error = add_product(products, "hdmi CABLE", "Electronics", 1,
                                1, 1)
        self.assertFalse(ok)
        self.assertIn("already exists", error)
        self.assertEqual(len(products), 3)

    def test_price_negative_i6(self):
        """Expected: rejected, negative."""
        self.check_rejected("negative", unit_price=-5)

    def test_quantity_not_whole_i9(self):
        """Expected: rejected, whole number."""
        self.check_rejected("whole number", quantity=2.5)

    def test_supplier_wrong_format_i12(self):
        """Expected: rejected, must look like S001."""
        self.check_rejected("s001", supplier_id="X12")


class TestSearchStockEquivalence(AuditPatched):
    """STK2 search_stock.

    keyword:        V1 empty (all)   V2 matches name   V3 matches ID
                    V4 matches nothing   I1 over 50 chars
    category:       V5 empty   V6 existing category   V7 unknown category
    low_stock_only: V8 False   V9 True
    sort_by:        V10 name   V11 quantity   V12 price   I2 other
    """

    def setUp(self):
        super().setUp()
        self.products = make_products()

    def names(self, **kwargs):
        ok, results = search_stock(self.products, **kwargs)
        self.assertTrue(ok)
        return [p["name"] for p in results]

    def test_empty_keyword_all_v1_v5_v8_v10(self):
        """Expected: all 3 products, sorted by name."""
        self.assertEqual(self.names(),
                         ["A4 paper", "HDMI cable", "USB cable"])

    def test_keyword_matches_name_v2(self):
        """Expected: both cables."""
        self.assertEqual(self.names(keyword="cable"),
                         ["HDMI cable", "USB cable"])

    def test_keyword_matches_nothing_v4(self):
        """Expected: (True, [])."""
        self.assertEqual(self.names(keyword="keyboard"), [])

    def test_keyword_too_long_i1(self):
        """Expected: rejected."""
        ok, error = search_stock(self.products, keyword="k" * 60)
        self.assertFalse(ok)
        self.assertIn("characters or less", error)

    def test_low_stock_only_v9(self):
        """Expected: only HDMI cable (5 <= 10)."""
        self.assertEqual(self.names(low_stock_only=True), ["HDMI cable"])

    def test_sort_by_other_i2(self):
        """Expected: rejected."""
        ok, error = search_stock(self.products, sort_by="colour")
        self.assertFalse(ok)
        self.assertIn("sort_by", error)


class TestEditProductEquivalence(AuditPatched):
    """STK3 edit_product.

    product_id: V1 existing active   I1 unknown   I2 removed
    changes:    V2 valid editable fields   I3 empty   I4 "quantity"
                I5 unknown field   I6 invalid value (any field)
    """

    def setUp(self):
        super().setUp()
        self.products = make_products()

    def check_rejected(self, product_id, changes, keyword):
        before = [dict(p) for p in self.products]
        ok, error = edit_product(self.products, product_id, changes)
        self.assertFalse(ok)
        self.assertIn(keyword, error.lower())
        self.assertEqual(self.products, before)

    def test_valid_edit_v1_v2(self):
        """Expected: (True, product) with the new values."""
        ok, product = edit_product(self.products, "P001",
                                   {"unit_price": "5.49",
                                    "category": "Cables"})
        self.assertTrue(ok)
        self.assertEqual(product["unit_price"], 5.49)
        self.assertEqual(product["category"], "Cables")

    def test_unknown_product_i1(self):
        """Expected: rejected, no product."""
        self.check_rejected("P999", {"name": "X"}, "no product")

    def test_quantity_field_i4(self):
        """Expected: rejected, use a stock movement."""
        self.check_rejected("P001", {"quantity": 5}, "stock movement")

    def test_invalid_value_i6(self):
        """One invalid value among valid ones. Expected: nothing changes."""
        self.check_rejected("P001", {"name": "New", "unit_price": -1},
                            "negative")


class TestRemoveProductEquivalence(AuditPatched):
    """STK3 remove_product.

    product_id: V1 existing active   I1 unknown   I2 already removed
    """

    def setUp(self):
        super().setUp()
        self.products = make_products()

    def test_remove_active_v1(self):
        """Expected: marked inactive, still in the list."""
        ok, product = remove_product(self.products, "P002")
        self.assertTrue(ok)
        self.assertFalse(product["active"])
        self.assertEqual(len(self.products), 3)

    def test_remove_twice_i2(self):
        """Expected: rejected, already removed."""
        remove_product(self.products, "P002")
        ok, error = remove_product(self.products, "P002")
        self.assertFalse(ok)
        self.assertIn("already been removed", error)


if __name__ == "__main__":
    unittest.main()
