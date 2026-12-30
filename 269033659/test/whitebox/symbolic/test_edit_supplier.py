"""Symbolic execution tests for edit_supplier (SUP3).

Symbols: ID = supplier id, IL = id in the list, CA = changes,
N = new name, E = new email, T = new phone, D = new lead time days
The loop runs once, with one supplier in the list.
"""

import unittest

from stock_control.suppliers import edit_supplier


class TestEditSupplierSymbolic(unittest.TestCase):

    def edit(self, supplier_id, changes):
        suppliers = [{"supplier_id": "S001", "name": "Paco"}]
        return edit_supplier(suppliers, supplier_id, changes)

    # P1: ID != IL
    def test_path_1(self):
        ok, result = self.edit("S002", {})
        self.assertFalse(ok)
        self.assertEqual(result, "Supplier not found")

    # P2: ID == IL and CA is empty
    def test_path_2(self):
        ok, result = self.edit("S001", {})
        self.assertFalse(ok)
        self.assertEqual(result, "No changes to save")

    # P3: conditions before are False and N in CA and N is empty
    def test_path_3(self):
        ok, result = self.edit("S001", {"name": ""})
        self.assertFalse(ok)
        self.assertEqual(result, "Name cannot be empty")

    # P4: conditions before are False and E in CA and E has no "@" or no "."
    def test_path_4(self):
        ok, result = self.edit("S001", {"name": "Ana", "email": "ana"})
        self.assertFalse(ok)
        self.assertEqual(result, "Invalid email")

    # P5: conditions before are False and T in CA and T is not 11 digits
    def test_path_5(self):
        ok, result = self.edit("S001", {"name": "Ana",
                                        "email": "ana@mail.com",
                                        "phone": "123"})
        self.assertFalse(ok)
        self.assertEqual(result, "Phone must have 11 digits")

    # P6: conditions before are False and D in CA and (D < 1 or D > 60)
    def test_path_6(self):
        ok, result = self.edit("S001", {"name": "Ana",
                                        "email": "ana@mail.com",
                                        "phone": "07872645638",
                                        "lead_time_days": 90})
        self.assertFalse(ok)
        self.assertEqual(result, "Lead time must be between 1 and 60 days")

    # P7: all the conditions are False so the supplier is updated
    def test_path_7(self):
        ok, result = self.edit("S001", {"name": "Ana",
                                        "email": "ana@mail.com",
                                        "phone": "07872645638",
                                        "lead_time_days": 10})
        self.assertTrue(ok)
        self.assertEqual(result["name"], "Ana")
        self.assertEqual(result["lead_time_days"], 10)


if __name__ == "__main__":
    unittest.main()
