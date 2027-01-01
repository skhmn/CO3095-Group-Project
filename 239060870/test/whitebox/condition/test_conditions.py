"""Condition testing for STK1 to STK9.

Technique: white-box (Lecture 8). Branch testing only checks each
decision as a whole. Condition testing looks inside decisions that join
several simple conditions with "and" / "or", and makes every simple
condition take both True and False at least once. Each test below lists
the condition it targets, written as C1 and C2 and ..., and a table of
inputs with the value each simple condition takes.

Because Python stops evaluating "and"/"or" as soon as the answer is known
(short-circuiting), a later condition is only evaluated when the earlier
ones allow it. Rows marked "-" mean the condition is not reached.

Tool: unittest.
"""

import unittest
from unittest.mock import patch

from stock_control import inventory as inv
from stock_control import stock_movements as sm
from stock_control import stock_reports as sr


def item(pid, name="Item", active=True, quantity=10, reorder=5,
         category="General", supplier=""):
    return {"product_id": pid, "name": name, "category": category,
            "unit_price": 1.0, "quantity": quantity,
            "reorder_level": reorder, "supplier_id": supplier,
            "active": active}


class ConditionCase(unittest.TestCase):

    def setUp(self):
        patcher = patch("stock_control.audit.log_event")
        patcher.start()
        self.addCleanup(patcher.stop)


class TestInventoryConditions(ConditionCase):

    def test_name_taken(self):
        """_name_taken:
        C1 product["active"] and C2 id != ignore_id and C3 same name

        C1 C2 C3 | decision
        F  -  -  | F  (removed product with same name)
        T  F  -  | F  (same product, ignored)
        T  T  F  | F  (different name)
        T  T  T  | T  (name taken)
        """
        cases = [(item("P1", "Mouse", active=False), "", False),
                 (item("P1", "Mouse"), "P1", False),
                 (item("P1", "Cable"), "", False),
                 (item("P1", "Mouse"), "", True)]
        for product, ignore, expected in cases:
            with self.subTest(product=product["name"], ignore=ignore):
                self.assertEqual(inv._name_taken([product], "mouse", ignore),
                                 expected)

    def test_supplier_format_in_add(self):
        """add_product:
        C1 supplier_id and not (C2 first letter is "S" and C3 rest digits)

        input  C1 C2 C3 | rejected?
        ""     F  -  -  | no
        "S001" T  T  T  | no
        "X001" T  F  -  | yes
        "S0A1" T  T  F  | yes
        """
        for supplier, rejected in (("", False), ("S001", False),
                                   ("X001", True), ("S0A1", True)):
            with self.subTest(supplier=supplier):
                ok, _ = inv.add_product([], "M", "C", 1, 1, 1, supplier)
                self.assertEqual(ok, not rejected)

    def test_search_keyword(self):
        """search_stock:
        C1 keyword and C2 not in name and C3 not in ID -> skip product

        keyword | C1 C2 C3 | kept?
        ""      | F  -  -  | yes
        "mou"   | T  F  -  | yes  (in the name)
        "p001"  | T  T  F  | yes  (in the ID)
        "zzz"   | T  T  T  | no
        """
        products = [item("P001", "Mouse")]
        for keyword, kept in (("", True), ("mou", True), ("p001", True),
                              ("zzz", False)):
            with self.subTest(keyword=keyword):
                ok, results = inv.search_stock(products, keyword=keyword)
                self.assertEqual(len(results), 1 if kept else 0)

    def test_edit_product_found(self):
        """edit_product:
        C1 product is None or C2 not product["active"] -> rejected

        id     | C1 C2 | rejected?
        P9     | T  -  | yes
        P2     | F  T  | yes  (removed)
        P1     | F  F  | no
        """
        products = [item("P1"), item("P2", active=False)]
        for pid, rejected in (("P9", True), ("P2", True), ("P1", False)):
            with self.subTest(pid=pid):
                ok, _ = inv.edit_product(products, pid, {"unit_price": 2})
                self.assertEqual(ok, not rejected)


class TestMovementConditions(ConditionCase):

    def test_reference_format(self):
        """record_incoming:
        C1 reference and not (C2 prefix PO/DN and C3 rest digits)
        """
        for reference, ok_expected in (("", True), ("PO12", True),
                                       ("DN12", True), ("XY12", False),
                                       ("PO1X", False)):
            with self.subTest(reference=reference):
                ok, _ = sm.record_incoming([item("P1")], [], "P1", 1, "u",
                                           reference)
                self.assertEqual(ok, ok_expected)

    def test_duplicate_reference(self):
        """record_incoming loop:
        C1 reference and C2 same reference and C3 same product

        ref    existing movement      | C1 C2 C3 | duplicate?
        ""     (PO1, P1)              | F  -  -  | no
        "PO2"  (PO1, P1)              | T  F  -  | no
        "PO1"  (PO1, P2)              | T  T  F  | no
        "PO1"  (PO1, P1)              | T  T  T  | yes
        """
        cases = [("", "P1", True), ("PO2", "P1", True), ("PO1", "P2", True),
                 ("PO1", "P1", False)]
        for reference, owner, ok_expected in cases:
            with self.subTest(reference=reference, owner=owner):
                movements = [{"movement_id": "M0001", "product_id": owner,
                              "reference": "PO1"}]
                ok, _ = sm.record_incoming([item("P1")], movements, "P1", 1,
                                           "u", reference)
                self.assertEqual(ok, ok_expected)

    def test_note_required(self):
        """record_outgoing: C1 reason != "sale" and C2 not note

        reason  note | C1 C2 | rejected?
        sale    ""   | F  -  | no
        other   "x"  | T  F  | no
        other   ""   | T  T  | yes
        """
        for reason, note, ok_expected in (("sale", "", True),
                                          ("other", "x", True),
                                          ("other", "", False)):
            with self.subTest(reason=reason, note=note):
                ok, _ = sm.record_outgoing([item("P1")], [], "P1", 1,
                                           reason, "u", note)
                self.assertEqual(ok, ok_expected)

    def test_stock_take_count(self):
        """record_stock_take:
        C1 is bool or C2 not int or C3 not 0 <= count <= MAX -> rejected

        count    | C1 C2 C3 | rejected?
        True     | T  -  -  | yes
        "5"      | F  T  -  | yes
        -1       | F  F  T  | yes
        5        | F  F  F  | no
        """
        for count, ok_expected in ((True, False), ("5", False), (-1, False),
                                   (5, True)):
            with self.subTest(count=count):
                ok, _ = sm.record_stock_take([item("P1")], [], {"P1": count},
                                             "u", "r")
                self.assertEqual(ok, ok_expected)


class TestReportConditions(unittest.TestCase):

    def setUp(self):
        self.products = [item("P1", "USB")]
        self.movements = [{"movement_id": "M0001", "product_id": "P1",
                           "type": "incoming", "date": "2026-12-05"}]

    def history(self, **kwargs):
        return sr.get_movement_history(self.products, self.movements,
                                       **kwargs)

    def test_product_and_type_checks(self):
        """C1 product_id and C2 unknown;  C3 movement_type and C4 invalid."""
        cases = [({}, True), ({"product_id": "P1"}, True),
                 ({"product_id": "P9"}, False),
                 ({"movement_type": "incoming"}, True),
                 ({"movement_type": "lost"}, False)]
        for kwargs, ok_expected in cases:
            with self.subTest(kwargs=kwargs):
                self.assertEqual(self.history(**kwargs)[0], ok_expected)

    def test_start_after_end(self):
        """C1 start and C2 end and C3 start > end -> rejected

        start       end        | C1 C2 C3 | rejected?
        ""          ""         | F  -  -  | no
        2026-12-01  ""         | T  F  -  | no
        2026-12-01  2026-12-09 | T  T  F  | no
        2026-12-09  2026-12-01 | T  T  T  | yes
        """
        cases = [("", "", True), ("2026-12-01", "", True),
                 ("2026-12-01", "2026-12-09", True),
                 ("2026-12-09", "2026-12-01", False)]
        for start, end, ok_expected in cases:
            with self.subTest(start=start, end=end):
                self.assertEqual(self.history(start_date=start,
                                              end_date=end)[0], ok_expected)

    def test_valuation_zero_stock(self):
        """C1 not include_zero_stock and C2 quantity == 0 -> left out."""
        zero = item("P2", quantity=0)
        cases = [(True, [zero], 1),                   # C1 F
                 (False, [item("P1")], 1),            # C1 T C2 F
                 (False, [zero], 0)]                  # C1 T C2 T
        for include, products, rows in cases:
            with self.subTest(include=include, rows=rows):
                ok, report = sr.stock_valuation_report(
                    products, include_zero_stock=include)
                self.assertEqual(len(report["rows"]), rows)


if __name__ == "__main__":
    unittest.main()
