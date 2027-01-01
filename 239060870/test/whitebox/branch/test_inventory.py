"""Branch testing for STK1 to STK3 (inventory.py).

Technique: white-box. Every decision (if, elif, for) in the code is made
to go both ways - True and False - at least once. Each test names the
decision and the outcome it forces. Branch coverage is stronger than
statement coverage: it also checks the "nothing happens" side of an if.

Tools: unittest; branch coverage measured with coverage.py:
    coverage run --branch -m unittest discover -s 239060870 -t .
    coverage report -m --include="stock_control/*"
"""

import os
import shutil
import tempfile
import unittest
from unittest.mock import patch

from stock_control import inventory as inv


def item(pid, name, active=True, quantity=1, reorder=1, category="General"):
    return {"product_id": pid, "name": name, "category": category,
            "unit_price": 1.0, "quantity": quantity,
            "reorder_level": reorder, "supplier_id": "", "active": active}


class BranchCase(unittest.TestCase):

    def setUp(self):
        patcher = patch("stock_control.audit.log_event")
        self.log_event = patcher.start()
        self.addCleanup(patcher.stop)


class TestFileBranches(BranchCase):

    def setUp(self):
        super().setUp()
        self.folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.folder)

    def test_load_file_exists_true_and_false(self):
        """'if not os.path.exists': True -> [], False -> file read."""
        path = os.path.join(self.folder, "p.json")
        self.assertEqual(inv.load_products(path), [])
        inv.save_products([item("P001", "A")], path)
        self.assertEqual(len(inv.load_products(path)), 1)

    def test_save_folder_true_and_false(self):
        """'if folder': True when the path has a folder, False when it is
        a bare file name (written in the current folder)."""
        inv.save_products([], os.path.join(self.folder, "sub", "p.json"))
        self.assertTrue(os.path.exists(os.path.join(self.folder, "sub")))
        cwd = os.getcwd()
        os.chdir(self.folder)
        self.addCleanup(os.chdir, cwd)
        inv.save_products([], "bare.json")
        self.assertTrue(os.path.exists("bare.json"))


class TestAddProductBranches(BranchCase):
    """STK1 add_product: each of the 9 ifs True once (error), and all of
    them False together (success)."""

    def add(self, products=None, **changes):
        args = {"name": "Mouse", "category": "Electronics",
                "unit_price": 1, "quantity": 1, "reorder_level": 1,
                "supplier_id": ""}
        args.update(changes)
        return inv.add_product([] if products is None else products, **args)

    def test_each_if_true(self):
        cases = [("not name", {"name": None}),
                 ("name too long", {"name": "n" * 51}),
                 ("not category", {"category": None}),
                 ("category too long", {"category": "c" * 31}),
                 ("bad supplier", {"supplier_id": "S0A"}),
                 ("price error", {"unit_price": "x"}),
                 ("quantity error", {"quantity": "x"}),
                 ("reorder error", {"reorder_level": "x"})]
        for decision, changes in cases:
            with self.subTest(decision=decision):
                self.assertFalse(self.add(**changes)[0])
        with self.subTest(decision="name taken"):
            self.assertFalse(self.add([item("P001", "Mouse")])[0])

    def test_all_ifs_false(self):
        """Supplier empty takes the False side of 'if supplier_id and ...'."""
        ok, product = self.add()
        self.assertTrue(ok)
        self.log_event.assert_called_once()


class TestSearchStockBranches(BranchCase):
    """STK2 search_stock."""

    def setUp(self):
        super().setUp()
        self.products = [item("P001", "Mouse", quantity=1, reorder=5),
                         item("P002", "Cable", quantity=9, reorder=5),
                         item("P003", "Old", active=False),
                         item("P004", "Desk", category="Furniture")]

    def ids(self, **kwargs):
        ok, results = inv.search_stock(self.products, **kwargs)
        self.assertTrue(ok)
        return [p["product_id"] for p in results]

    def test_validation_ifs_true(self):
        self.assertFalse(inv.search_stock([], sort_by="size")[0])
        self.assertFalse(inv.search_stock([], keyword="k" * 51)[0])

    def test_filter_ifs_true_and_false(self):
        """inactive True (P003 skipped); keyword True (Cable skipped),
        category True (Desk skipped), low stock True (Cable skipped)."""
        self.assertEqual(self.ids(), ["P002", "P004", "P001"])
        self.assertEqual(self.ids(keyword="mou"), ["P001"])
        self.assertEqual(self.ids(category="general"), ["P002", "P001"])
        self.assertEqual(self.ids(low_stock_only=True), ["P004", "P001"])

    def test_sort_if_elif_else(self):
        """sort_by quantity (if True), price (elif True), name (else)."""
        # P001 and P004 both have 1 in stock, so the tie goes by name
        self.assertEqual(self.ids(sort_by="quantity"),
                         ["P004", "P001", "P002"])
        self.assertEqual(len(self.ids(sort_by="price")), 3)
        self.assertEqual(self.ids(sort_by="name"), ["P002", "P004", "P001"])


class TestEditProductBranches(BranchCase):
    """STK3 edit_product: every if/elif in both loops."""

    def setUp(self):
        super().setUp()
        self.products = [item("P001", "Mouse"), item("P002", "Cable"),
                         item("P003", "Old", active=False)]

    def edit(self, changes, pid="P001"):
        return inv.edit_product(self.products, pid, changes)

    def test_product_check_true(self):
        self.assertFalse(self.edit({"name": "X"}, "P009")[0])   # None
        self.assertFalse(self.edit({"name": "X"}, "P003")[0])   # inactive

    def test_first_loop_branches(self):
        self.assertFalse(self.edit({})[0])                     # not changes
        self.assertFalse(self.edit({"quantity": 5})[0])        # quantity
        self.assertFalse(self.edit({"colour": "red"})[0])      # other field

    def test_second_loop_each_field_branch_true(self):
        cases = [{"name": ""}, {"category": "c" * 31}, {"name": "cable"},
                 {"unit_price": -1}, {"reorder_level": 1.5},
                 {"supplier_id": "ZZ"}]
        for changes in cases:
            with self.subTest(changes=changes):
                self.assertFalse(self.edit(changes)[0])

    def test_second_loop_each_field_branch_false(self):
        """name kept the same (name taken False because own ID ignored),
        category, price, reorder and empty supplier all valid."""
        ok, product = self.edit({"name": "Mouse", "category": "IT",
                                 "unit_price": 2, "reorder_level": 3,
                                 "supplier_id": ""})
        self.assertTrue(ok)
        self.assertEqual(product["category"], "IT")


class TestRemoveProductBranches(BranchCase):

    def test_both_ifs_true_and_false(self):
        products = [item("P001", "Mouse")]
        self.assertFalse(inv.remove_product(products, "P002")[0])
        self.assertTrue(inv.remove_product(products, "P001")[0])
        self.assertFalse(inv.remove_product(products, "P001")[0])


if __name__ == "__main__":
    unittest.main()
