"""Branch testing for the load and save functions."""

import os
import unittest

from stock_control.purchase_orders import (load_purchase_orders,
                                           save_purchase_orders)
from stock_control.suppliers import load_suppliers, save_suppliers

TEST_FILE = "test_file.json"
TEST_FOLDER = "test_folder"


class TestLoadSaveBranch(unittest.TestCase):

    # runs after each test, deletes the files created
    def tearDown(self):
        path = os.path.join(TEST_FOLDER, TEST_FILE)
        if os.path.exists(TEST_FILE):
            os.remove(TEST_FILE)
        if os.path.exists(path):
            os.remove(path)
            os.rmdir(TEST_FOLDER)

    # branch: the file does not exist -> True
    def test_file_not_found(self):
        self.assertEqual(load_suppliers("nothing.json"), [])
        self.assertEqual(load_purchase_orders("nothing.json"), [])

    # branches: the file exists, save without folder -> False
    def test_suppliers_without_folder(self):
        save_suppliers([{"supplier_id": "S001"}], TEST_FILE)
        self.assertEqual(load_suppliers(TEST_FILE),
                         [{"supplier_id": "S001"}])

    # branch: save with folder -> True
    def test_suppliers_with_folder(self):
        path = os.path.join(TEST_FOLDER, TEST_FILE)
        save_suppliers([{"supplier_id": "S001"}], path)
        self.assertEqual(load_suppliers(path), [{"supplier_id": "S001"}])

    # branches: the file exists, save without folder -> False
    def test_orders_without_folder(self):
        save_purchase_orders([{"order_id": "PO001"}], TEST_FILE)
        self.assertEqual(load_purchase_orders(TEST_FILE),
                         [{"order_id": "PO001"}])

    # branch: save with folder -> True
    def test_orders_with_folder(self):
        path = os.path.join(TEST_FOLDER, TEST_FILE)
        save_purchase_orders([{"order_id": "PO001"}], path)
        self.assertEqual(load_purchase_orders(path),
                         [{"order_id": "PO001"}])

    # branch: except, the file is not JSON
    def test_wrong_json(self):
        with open(TEST_FILE, "w") as file:
            file.write("this is not json")
        self.assertEqual(load_suppliers(TEST_FILE), [])

    # branch: the content is not a list -> True
    def test_not_a_list(self):
        with open(TEST_FILE, "w") as file:
            file.write("{}")
        self.assertEqual(load_suppliers(TEST_FILE), [])


if __name__ == "__main__":
    unittest.main()
