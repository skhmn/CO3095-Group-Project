"""Statement testing for STK1 to STK3 (inventory.py).

Technique: white-box. Test cases are chosen by reading the code so that
every statement in every function runs at least once: each "return False"
line and each success path. The comment on
each test lists the statements (by what they do) that it reaches.

Tools: unittest; statement coverage measured with coverage.py:
    coverage run -m unittest discover -s 239060870 -t .
    coverage report -m --include="stock_control/*"
"""

import os
import shutil
import tempfile
import unittest
from unittest.mock import patch

from stock_control import inventory as inv


def item(pid, name, active=True, quantity=1, reorder=1):
    return {"product_id": pid, "name": name, "category": "General",
            "unit_price": 1.0, "quantity": quantity,
            "reorder_level": reorder, "supplier_id": "", "active": active}


class StatementCase(unittest.TestCase):

    def setUp(self):
        patcher = patch("stock_control.audit.log_event")
        self.log_event = patcher.start()
        self.addCleanup(patcher.stop)


class TestFileStatements(StatementCase):
    """load_products and save_products."""

    def setUp(self):
        super().setUp()
        self.folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.folder)

    def test_load_missing_file(self):
        """Runs: exists check, return []."""
        path = os.path.join(self.folder, "missing.json")
        self.assertEqual(inv.load_products(path), [])

    def test_save_into_new_folder_then_load(self):
        """Runs: dirname, makedirs, json.dump; then open and json.load."""
        path = os.path.join(self.folder, "data", "products.json")
        products = [item("P001", "Mouse")]
        inv.save_products(products, path)
        self.assertEqual(inv.load_products(path), products)


class TestAddProductStatements(StatementCase):
    """STK1: one test per 'return False' line plus the success path."""

    def add(self, products=None, **changes):
        args = {"name": "Mouse", "category": "Electronics",
                "unit_price": 1, "quantity": 1, "reorder_level": 1,
                "supplier_id": "S001"}
        args.update(changes)
        return inv.add_product([] if products is None else products, **args)

    def test_every_error_return(self):
        cases = [{"name": ""}, {"name": "n" * 51}, {"category": ""},
                 {"category": "c" * 31}, {"supplier_id": "X1"},
                 {"unit_price": -1}, {"quantity": -1},
                 {"reorder_level": -1}]
        for changes in cases:
            with self.subTest(changes=list(changes)):
                self.assertFalse(self.add(**changes)[0])
        self.assertFalse(self.add([item("P001", "Mouse")])[0])

    def test_success_path_logs_event(self):
        """Runs: build dict, append, audit.log_event, return True."""
        products = []
        ok, product = self.add(products)
        self.assertTrue(ok)
        self.assertEqual(products, [product])
        self.log_event.assert_called_once()


class TestSearchStockStatements(StatementCase):
    """STK2."""

    def test_error_returns(self):
        self.assertFalse(inv.search_stock([], sort_by="x")[0])
        self.assertFalse(inv.search_stock([], keyword="k" * 51)[0])

    def test_every_continue_and_every_sort(self):
        """Products chosen so each 'continue' runs once, then each of the
        three sort statements runs once."""
        products = [item("P001", "Kept", quantity=1, reorder=5),
                    item("P002", "Removed", active=False),
                    item("P003", "Other name"),
                    dict(item("P004", "Kept 2"), category="Food"),
                    item("P005", "Kept 3", quantity=50, reorder=5)]
        ok, results = inv.search_stock(products, keyword="kept",
                                       category="general",
                                       low_stock_only=True)
        self.assertEqual([p["product_id"] for p in results], ["P001"])
        for sort_by in ("name", "quantity", "price"):
            self.assertTrue(inv.search_stock(products, sort_by=sort_by)[0])


class TestEditRemoveStatements(StatementCase):
    """STK3."""

    def setUp(self):
        super().setUp()
        self.products = [item("P001", "Mouse"), item("P002", "Cable")]

    def edit(self, changes, pid="P001"):
        return inv.edit_product(self.products, pid, changes)

    def test_every_error_return(self):
        cases = [("P009", {"name": "X"}), ("P001", {}),
                 ("P001", {"quantity": 1}), ("P001", {"size": 1}),
                 ("P001", {"name": ""}), ("P001", {"name": "n" * 51}),
                 ("P001", {"name": "cable"}), ("P001", {"unit_price": -1}),
                 ("P001", {"reorder_level": -1}),
                 ("P001", {"supplier_id": "X"})]
        for pid, changes in cases:
            with self.subTest(pid=pid, changes=changes):
                self.assertFalse(self.edit(changes, pid)[0])

    def test_success_runs_every_field_branch(self):
        ok, product = self.edit({"name": "Mouse 2", "category": "IT",
                                 "unit_price": 3, "reorder_level": 2,
                                 "supplier_id": "S002"})
        self.assertTrue(ok)
        self.log_event.assert_called_once()

    def test_remove_every_statement(self):
        self.assertFalse(inv.remove_product(self.products, "P009")[0])
        self.assertTrue(inv.remove_product(self.products, "P001")[0])
        self.assertFalse(inv.remove_product(self.products, "P001")[0])
        self.log_event.assert_called_once()


if __name__ == "__main__":
    unittest.main()
