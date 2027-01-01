"""Branch testing for add_supplier (SUP1)."""

import unittest

from stock_control.suppliers import add_supplier


class TestAddSupplierBranch(unittest.TestCase):

    def setUp(self):
        self.suppliers = [{"supplier_id": "S001", "name": "Fresh Foods"}]

    def add(self, name, email, phone, category, days):
        return add_supplier(self.suppliers, name, email, phone, category,
                            days)

    # all the ifs are False, the supplier is created
    def test_all_false(self):
        ok, result = self.add("Paco", "paco@mail.com", "07872645638",
                              "food", 10)
        self.assertTrue(ok)
        self.assertEqual(result["supplier_id"], "S002")

    # branch: name is empty -> True
    def test_empty_name(self):
        ok, result = self.add("  ", "paco@mail.com", "07872645638",
                              "food", 10)
        self.assertFalse(ok)
        self.assertEqual(result, "Name cannot be empty")

    # branch: name longer than 50 -> True
    def test_long_name(self):
        ok, result = self.add("a" * 70, "paco@mail.com", "07872645638",
                              "food", 10)
        self.assertFalse(ok)
        self.assertEqual(result, "Name is too long (max 50 characters)")

    # branch: name already in the list -> True
    def test_name_exists(self):
        ok, result = self.add("fresh foods", "paco@mail.com", "07872645638",
                              "food", 10)
        self.assertFalse(ok)
        self.assertEqual(result, "A supplier with this name already exists")

    # branch: wrong email -> True
    def test_wrong_email(self):
        ok, result = self.add("Paco", "paco", "07872645638", "food", 10)
        self.assertFalse(ok)
        self.assertEqual(result, "Invalid email")

    # branch: phone is not only digits -> True
    def test_phone_not_digits(self):
        ok, result = self.add("Paco", "paco@mail.com", "phone", "food", 10)
        self.assertFalse(ok)
        self.assertEqual(result, "Phone must contain only digits")

    # branch: phone length is not 11 -> True
    def test_phone_length(self):
        ok, result = self.add("Paco", "paco@mail.com", "123", "food", 10)
        self.assertFalse(ok)
        self.assertEqual(result, "Phone must have 11 digits")

    # branch: category not in the list -> True
    def test_wrong_category(self):
        ok, result = self.add("Paco", "paco@mail.com", "07872645638",
                              "cars", 10)
        self.assertFalse(ok)
        self.assertEqual(result, "Invalid category")

    # branch: lead time out of range -> True
    def test_wrong_lead_time(self):
        ok, result = self.add("Paco", "paco@mail.com", "07872645638",
                              "food", 90)
        self.assertFalse(ok)
        self.assertEqual(result, "Lead time must be between 1 and 60 days")


if __name__ == "__main__":
    unittest.main()
