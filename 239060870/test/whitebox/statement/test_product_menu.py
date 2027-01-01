"""Statement testing for the product and stock menu (product_menu.py).

Technique: white-box. The menu functions read from the keyboard and
print, so input() is replaced by a list of typed answers and print() is
captured. The answers are chosen so the main menu options run, with
their "Error:" and success paths. The data files are redirected to a
temporary folder so the real data/ files are never touched.

Tools: unittest and unittest.mock; coverage measured with coverage.py.
"""

import io
import os
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from stock_control import product_menu as menu


class MenuCase(unittest.TestCase):

    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.folder)
        for name, target in (
                ("PRODUCTS_FILE", "products.json"),
                ("MOVEMENTS_FILE", "movements.json")):
            patcher = patch.object(menu, name,
                                   os.path.join(self.folder, target))
            patcher.start()
            self.addCleanup(patcher.stop)
        patcher = patch("stock_control.audit.log_event")
        patcher.start()
        self.addCleanup(patcher.stop)
        self.products, self.movements = [], []

    def run_with(self, answers, function, *args):
        """Call function with the given typed answers; return the output."""
        output = io.StringIO()
        with patch("builtins.input", side_effect=answers), \
                redirect_stdout(output):
            function(*args)
        return output.getvalue()

    def add_sample(self):
        self.run_with(["USB cable", "Electronics", "4.99", "30", "10",
                       "S001"], menu.add_product_option, self.products)


class TestProductOptions(MenuCase):

    def test_add_success_and_error(self):
        self.add_sample()
        self.assertEqual(len(self.products), 1)
        out = self.run_with(["", "X", "1", "1", "1", ""],
                            menu.add_product_option, self.products)
        self.assertIn("Error:", out)

    def test_search_results_none_and_error(self):
        self.add_sample()
        out = self.run_with(["usb", "", "n", ""], menu.search_stock_option,
                            self.products)
        self.assertIn("P001 USB cable", out)
        out = self.run_with(["zzz", "", "n", "price"],
                            menu.search_stock_option, self.products)
        self.assertIn("No products found", out)
        out = self.run_with(["", "", "y", "colour"],
                            menu.search_stock_option, self.products)
        self.assertIn("Error:", out)


class TestStockOptions(MenuCase):

    def setUp(self):
        super().setUp()
        self.add_sample()

    def test_incoming_success_and_error(self):
        out = self.run_with(["P001", "20", "PO0001", "sd608", ""],
                            menu.incoming_option, self.products,
                            self.movements)
        self.assertIn("stock is now 50", out)
        out = self.run_with(["P001", "0", "", "sd608", ""],
                            menu.incoming_option, self.products,
                            self.movements)
        self.assertIn("Error:", out)

    def test_outgoing_low_warning_and_error(self):
        out = self.run_with(["P001", "25", "sale", "", "sd608", ""],
                            menu.outgoing_option, self.products,
                            self.movements)
        self.assertIn("Warning", out)
        out = self.run_with(["P001", "1", "lost", "", "sd608", ""],
                            menu.outgoing_option, self.products,
                            self.movements)
        self.assertIn("Error:", out)

    def test_history_none_some_and_error(self):
        out = self.run_with(["", "", "", "", "n"], menu.history_option,
                            self.products, self.movements)
        self.assertIn("No movements found", out)
        self.run_with(["P001", "5", "", "sd608", ""], menu.incoming_option,
                      self.products, self.movements)
        out = self.run_with(["P001", "", "", "", "y"], menu.history_option,
                            self.products, self.movements)
        self.assertIn("M0001", out)
        out = self.run_with(["P999", "", "", "", "n"], menu.history_option,
                            self.products, self.movements)
        self.assertIn("Error:", out)

    def test_stock_take_success_bad_count_and_error(self):
        out = self.run_with(["P001", "abc", "P001", "28", "", "sd608",
                             "monthly", ""], menu.stock_take_option,
                            self.products, self.movements)
        self.assertIn("Count must be a whole number", out)
        self.assertIn("difference: -2", out)
        out = self.run_with(["", "sd608", "monthly", ""],
                            menu.stock_take_option, self.products,
                            self.movements)
        self.assertIn("Error:", out)


class TestMainProductMenu(MenuCase):

    def test_every_menu_choice(self):
        """Choose every option once (each with input that ends quickly),
        then an invalid choice, then 0 to go back."""
        answers = (["1", "", "", "", "", "", ""]
                   + ["2", "", "", "n", ""]
                   + ["3", "P001", "", "", "", "", ""]
                   + ["4", "P001", "n"]
                   + ["5", "P001", "1", "", "u", ""]
                   + ["6", "P001", "1", "sale", "", "u", ""]
                   + ["7", "", "", ""]
                   + ["8", "", "", "", "", "n"]
                   + ["9", "", "", "n"]
                   + ["10", "", "u", "r", ""]
                   + ["99", "0"])
        out = self.run_with(answers, menu.product_menu)
        self.assertIn("Invalid option", out)
        self.assertEqual(out.count("Products and stock"), 12)


if __name__ == "__main__":
    unittest.main()
