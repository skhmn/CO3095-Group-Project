"""Branch testing for edit_supplier (SUP3)."""

import unittest

from stock_control.suppliers import edit_supplier


class TestEditSupplierBranch(unittest.TestCase):

    def setUp(self):
        self.suppliers = [
            {"supplier_id": "S001", "name": "Paco", "active": True},
            {"supplier_id": "S002", "name": "Fresh Foods", "active": True}
        ]

    # branches: every field is in changes -> True, every error -> False
    def test_change_all_fields(self):
        changes = {"name": "Ana", "email": "ana@mail.com",
                   "phone": "07999999999", "lead_time_days": 20}
        ok, result = edit_supplier(self.suppliers, "S001", changes)
        self.assertTrue(ok)
        self.assertEqual(result["name"], "Ana")
        self.assertEqual(result["lead_time_days"], 20)

    # branches: no field to check is in changes -> False
    def test_change_only_active(self):
        ok, result = edit_supplier(self.suppliers, "S002", {"active": False})
        self.assertTrue(ok)
        self.assertFalse(result["active"])

    # branch: supplier is None -> True
    def test_supplier_not_found(self):
        ok, result = edit_supplier(self.suppliers, "S050", {"name": "Ana"})
        self.assertFalse(ok)
        self.assertEqual(result, "Supplier not found")

    # branch: changes is empty -> True
    def test_no_changes(self):
        ok, result = edit_supplier(self.suppliers, "S001", {})
        self.assertFalse(ok)
        self.assertEqual(result, "No changes to save")

    # branch: name is empty -> True
    def test_empty_name(self):
        ok, result = edit_supplier(self.suppliers, "S001", {"name": " "})
        self.assertFalse(ok)
        self.assertEqual(result, "Name cannot be empty")

    # branch: wrong email -> True
    def test_wrong_email(self):
        ok, result = edit_supplier(self.suppliers, "S001", {"email": "ana"})
        self.assertFalse(ok)
        self.assertEqual(result, "Invalid email")

    # branch: wrong phone -> True
    def test_wrong_phone(self):
        ok, result = edit_supplier(self.suppliers, "S001", {"phone": "123"})
        self.assertFalse(ok)
        self.assertEqual(result, "Phone must have 11 digits")

    # branch: lead time out of range -> True
    def test_wrong_lead_time(self):
        ok, result = edit_supplier(self.suppliers, "S001",
                                   {"lead_time_days": 90})
        self.assertFalse(ok)
        self.assertEqual(result, "Lead time must be between 1 and 60 days")


if __name__ == "__main__":
    unittest.main()
