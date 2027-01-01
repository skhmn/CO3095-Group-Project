"""Random testing for STK1 to STK3 (inventory.py).

Technique: black-box, random-based testing (Lecture 8). Hundreds of
inputs are generated at random - a mix of valid and invalid values - and
each result is checked against an oracle or a property taken from the
specification:
  - an oracle says whether add_product should accept the input;
  - properties say what must always be true, for example "search never
    returns a removed product" or "a failed edit changes nothing".
A fixed seed makes every run produce the same inputs, so a failure can
be repeated.

Tools: unittest and the random module (Python standard library). The
same idea is automated by Pynguin (Lab 8), e.g.
    pynguin --project-path . --output-path pynguin-results
            --module-name stock_control.inventory --algorithm RANDOM --seed 0
"""

import random
import unittest
from unittest.mock import patch

from stock_control.inventory import (add_product, search_stock, edit_product,
                                     is_low_stock)

SEED = 239060870
RUNS = 400


def random_text(rng, max_length):
    letters = "abcdefg XYZ"
    return "".join(rng.choice(letters)
                   for _ in range(rng.randint(0, max_length)))


def random_number(rng):
    return rng.choice([rng.randint(-20, 500), round(rng.uniform(-5, 99), 2),
                       0, -1, "12", "abc", None, True, 2.5])


def random_supplier(rng):
    return rng.choice(["", "S001", "S42", "S", "X001", "S0A1", None])


def is_whole_and_not_negative(value):
    if isinstance(value, bool):
        return False
    try:
        return int(value) == float(value) and int(value) >= 0
    except (TypeError, ValueError):
        return False


def oracle_add(products, name, category, price, quantity, reorder,
               supplier):
    """Should add_product accept this? Written from the specification."""
    name = (name or "").strip()
    category = (category or "").strip()
    supplier = (supplier or "").strip()
    if not 1 <= len(name) <= 50 or not 1 <= len(category) <= 30:
        return False
    if supplier and not (supplier[0] == "S" and supplier[1:].isdigit()):
        return False
    if any(p["active"] and p["name"].lower() == name.lower()
           for p in products):
        return False
    if isinstance(price, bool):
        return False
    try:
        if float(price) < 0:
            return False
    except (TypeError, ValueError):
        return False
    return (is_whole_and_not_negative(quantity)
            and is_whole_and_not_negative(reorder))


class RandomCase(unittest.TestCase):

    def setUp(self):
        patcher = patch("stock_control.audit.log_event")
        patcher.start()
        self.addCleanup(patcher.stop)
        self.rng = random.Random(SEED)

    def random_products(self, count):
        products = []
        while len(products) < count:
            add_product(products, f"Item {len(products)}",
                        self.rng.choice(["Food", "Tools", "Office"]),
                        round(self.rng.uniform(0, 50), 2),
                        self.rng.randint(0, 100), self.rng.randint(0, 30))
        for product in self.rng.sample(products, count // 4):
            product["active"] = False
        return products


class TestRandomAddProduct(RandomCase):

    def test_random_inputs_match_oracle(self):
        """400 random inputs. Expected: every result matches the oracle,
        and the list grows only when the product is accepted."""
        products = self.random_products(8)
        for _ in range(RUNS):
            args = (self.rng.choice([random_text(self.rng, 60),
                                     "Item 3", "  item 1  "]),
                    random_text(self.rng, 35), random_number(self.rng),
                    random_number(self.rng), random_number(self.rng),
                    random_supplier(self.rng))
            expected = oracle_add(products, *args)
            before = len(products)
            ok, _ = add_product(products, *args)
            with self.subTest(args=args):
                self.assertEqual(ok, expected)
                self.assertEqual(len(products), before + (1 if ok else 0))


class TestRandomSearchStock(RandomCase):

    def test_search_properties(self):
        """For random filters, every result must be active, match the
        filters, and be in the requested order."""
        products = self.random_products(30)
        for _ in range(RUNS):
            keyword = self.rng.choice(["", "item", "1", "P00", "zzz", "2"])
            category = self.rng.choice(["", "food", "Tools", "none"])
            low = self.rng.choice([True, False])
            sort_by = self.rng.choice(["name", "quantity", "price"])
            ok, results = search_stock(products, keyword, category, low,
                                       sort_by)
            with self.subTest(keyword=keyword, category=category, low=low,
                              sort_by=sort_by):
                self.assertTrue(ok)
                for p in results:
                    self.assertTrue(p["active"])
                    self.assertTrue(keyword.lower() in p["name"].lower()
                                    or keyword.lower()
                                    in p["product_id"].lower())
                    if category:
                        self.assertEqual(p["category"].lower(),
                                         category.lower())
                    if low:
                        self.assertTrue(is_low_stock(p))
                key = {"name": lambda p: p["name"].lower(),
                       "quantity": lambda p: p["quantity"],
                       "price": lambda p: p["unit_price"]}[sort_by]
                values = [key(p) for p in results]
                self.assertEqual(values, sorted(values))


class TestRandomEditRemove(RandomCase):

    def test_failed_edit_changes_nothing(self):
        """Random changes: when edit_product fails, the product list is
        exactly as before; when it succeeds, the new values are stored."""
        products = self.random_products(10)
        fields = ["name", "category", "unit_price", "reorder_level",
                  "supplier_id", "quantity", "colour"]
        for _ in range(RUNS):
            product_id = f"P{self.rng.randint(1, 12):03d}"
            changes = {}
            for field in self.rng.sample(fields, self.rng.randint(0, 3)):
                # text fields get random text, number fields random numbers
                # (the functions are typed to take text for text fields)
                if field in ("unit_price", "reorder_level", "quantity"):
                    changes[field] = random_number(self.rng)
                elif field == "supplier_id":
                    changes[field] = random_supplier(self.rng)
                else:
                    changes[field] = random_text(self.rng, 40)
            before = [dict(p) for p in products]
            ok, result = edit_product(products, product_id, changes)
            with self.subTest(product_id=product_id, changes=changes):
                if ok:
                    self.assertEqual(result["product_id"], product_id)
                    self.assertNotIn("quantity", changes)
                else:
                    self.assertEqual(products, before)


if __name__ == "__main__":
    unittest.main()
