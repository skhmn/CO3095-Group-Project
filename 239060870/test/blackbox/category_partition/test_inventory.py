"""Category partition tests for STK1 to STK3 (inventory.py).

Technique: black-box, category partition method (Lab 7). For each function
the inputs were split into categories and choices in a TSL specification
(tsl/stk1_add_product, tsl/stk2_search_stock,
tsl/stk3_edit_remove_product). TSLgenerator turned these into test frames
(the matching .tsl files), and each frame below is one concrete test case,
numbered the same as its frame. [error] and [single] choices are tested
once each; the other choices are combined.

Tools: TSLgenerator (test frames), unittest (running the tests).
To regenerate a frame file:
    TSLgenerator-linux tsl/stk1_add_product -o tsl/stk1_add_product.tsl
"""

import unittest
from unittest.mock import patch

from stock_control.inventory import (add_product, search_stock, edit_product,
                                     remove_product)


def sample_products():
    products = []
    add_product(products, "USB cable", "Electronics", 4.99, 120, 20, "S001")
    add_product(products, "HDMI cable", "Electronics", 7.50, 5, 10, "S001")
    add_product(products, "A4 paper", "Stationery", 3.25, 300, 50, "S002")
    return products


class CategoryCase(unittest.TestCase):

    def setUp(self):
        patcher = patch("stock_control.audit.log_event")
        patcher.start()
        self.addCleanup(patcher.stop)


class TestAddProductFrames(CategoryCase):
    """STK1 add_product: 27 frames (tsl/stk1_add_product.tsl)."""

    # Concrete value for each choice.
    PRICE = {"Zero": 0, "Positive": 4.99}
    WHOLE = {"Zero": 0, "Positive": 25}
    SUPPLIER = {"Empty": "", "Valid format": "S001"}

    # Frames 1-11: one invalid choice each (<error>), the rest valid.
    ERROR_FRAMES = [
        (1, "name empty", {"name": ""}),
        (2, "name longer than 50", {"name": "n" * 51}),
        (3, "name already used", {"name": "usb cable"}),
        (4, "category empty", {"category": ""}),
        (5, "category longer than 30", {"category": "c" * 31}),
        (6, "price negative", {"unit_price": -1}),
        (7, "price not a number", {"unit_price": "abc"}),
        (8, "quantity negative", {"quantity": -1}),
        (9, "quantity not whole", {"quantity": 2.5}),
        (10, "reorder level negative", {"reorder_level": -1}),
        (11, "supplier invalid format", {"supplier_id": "X99"}),
    ]

    def args(self, **changes):
        args = {"name": "Mouse", "category": "Electronics",
                "unit_price": 4.99, "quantity": 25, "reorder_level": 25,
                "supplier_id": "S001"}
        args.update(changes)
        return args

    def test_error_frames_1_to_11(self):
        """Expected: every error frame is rejected and nothing is added."""
        for frame, description, changes in self.ERROR_FRAMES:
            with self.subTest(frame=frame, case=description):
                products = sample_products()
                ok, error = add_product(products, **self.args(**changes))
                self.assertFalse(ok)
                self.assertEqual(len(products), 3)

    def test_valid_frames_12_to_27(self):
        """Frames 12-27: every combination of price, quantity, reorder
        level and supplier choices. Expected: all accepted, values kept."""
        frame = 12
        for price in ("Zero", "Positive"):
            for quantity in ("Zero", "Positive"):
                for reorder in ("Zero", "Positive"):
                    for supplier in ("Empty", "Valid format"):
                        with self.subTest(frame=frame):
                            products = sample_products()
                            ok, product = add_product(products, **self.args(
                                unit_price=self.PRICE[price],
                                quantity=self.WHOLE[quantity],
                                reorder_level=self.WHOLE[reorder],
                                supplier_id=self.SUPPLIER[supplier]))
                            self.assertTrue(ok)
                            self.assertEqual(product["quantity"],
                                             self.WHOLE[quantity])
                            self.assertEqual(product["supplier_id"],
                                             self.SUPPLIER[supplier])
                            self.assertEqual(len(products), 4)
                        frame += 1
        self.assertEqual(frame, 28)


class TestSearchStockFrames(CategoryCase):
    """STK2 search_stock: 18 frames (tsl/stk2_search_stock.tsl).

    Data: USB cable (P001, Electronics, 120/20), HDMI cable (P002,
    Electronics, 5/10, low), A4 paper (P003, Stationery, 300/50).
    """

    KEYWORD = {"Empty": "", "Matches a name": "cable",
               "Matches an ID": "P002"}
    CATEGORY = {"Empty": "", "Existing category": "Electronics"}

    # (frame, keyword, category, low only, expected names sorted by name)
    FRAMES = [
        (7, "Empty", "Empty", False,
         ["A4 paper", "HDMI cable", "USB cable"]),
        (8, "Empty", "Empty", True, ["HDMI cable"]),
        (9, "Empty", "Existing category", False,
         ["HDMI cable", "USB cable"]),
        (10, "Empty", "Existing category", True, ["HDMI cable"]),
        (11, "Matches a name", "Empty", False, ["HDMI cable", "USB cable"]),
        (12, "Matches a name", "Empty", True, ["HDMI cable"]),
        (13, "Matches a name", "Existing category", False,
         ["HDMI cable", "USB cable"]),
        (14, "Matches a name", "Existing category", True, ["HDMI cable"]),
        (15, "Matches an ID", "Empty", False, ["HDMI cable"]),
        (16, "Matches an ID", "Empty", True, ["HDMI cable"]),
        (17, "Matches an ID", "Existing category", False, ["HDMI cable"]),
        (18, "Matches an ID", "Existing category", True, ["HDMI cable"]),
    ]

    def search(self, **kwargs):
        return search_stock(sample_products(), **kwargs)

    def names(self, **kwargs):
        ok, results = self.search(**kwargs)
        self.assertTrue(ok)
        return [p["name"] for p in results]

    def test_frame_2_keyword_too_long(self):
        self.assertFalse(self.search(keyword="k" * 51)[0])

    def test_frame_6_invalid_sort(self):
        self.assertFalse(self.search(sort_by="size")[0])

    def test_frames_7_to_18(self):
        for frame, keyword, category, low, expected in self.FRAMES:
            with self.subTest(frame=frame):
                self.assertEqual(self.names(keyword=self.KEYWORD[keyword],
                                            category=self.CATEGORY[category],
                                            low_stock_only=low),
                                 expected)


class TestEditRemoveFrames(CategoryCase):
    """STK3 edit_product and remove_product: 9 frames
    (tsl/stk3_edit_remove_product.tsl)."""

    def setUp(self):
        super().setUp()
        self.products = sample_products()
        remove_product(self.products, "P003")

    def edit_rejected(self, product_id, changes):
        before = [dict(p) for p in self.products]
        ok, _ = edit_product(self.products, product_id, changes)
        self.assertFalse(ok)
        self.assertEqual(self.products, before)

    def test_frame_1_unknown_id(self):
        self.edit_rejected("P999", {"name": "X"})
        self.assertFalse(remove_product(self.products, "P999")[0])

    def test_frame_4_quantity_field(self):
        self.edit_rejected("P001", {"quantity": 1})

    def test_frame_7_edit_one_field(self):
        ok, product = edit_product(self.products, "P001",
                                   {"name": "USB-C cable"})
        self.assertTrue(ok)
        self.assertEqual(product["name"], "USB-C cable")

    def test_frame_9_remove_active(self):
        ok, product = remove_product(self.products, "P001")
        self.assertTrue(ok)
        self.assertFalse(product["active"])


if __name__ == "__main__":
    unittest.main()
