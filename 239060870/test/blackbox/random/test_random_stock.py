"""Random testing for STK4 to STK9 (stock_movements.py, stock_reports.py).

Technique: black-box, random-based testing (Lecture 8). A long random
sequence of stock operations (incoming, outgoing, write-offs and stock
takes, valid and invalid) is run, and after every step properties from
the specification are checked:
  - stock is never below 0 or above the maximum;
  - every successful operation adds exactly one movement per change, and
    a failed one adds none and changes no stock;
  - each movement's stock_after equals the product's stock at that time;
  - adding up all movements gives the change in stock (nothing is lost);
  - alerts, history and the valuation report agree with the products.
A fixed seed makes every run repeatable.

Tools: unittest and the random module (Python standard library).
"""

import random
import unittest
from unittest.mock import patch

from stock_control.inventory import add_product, is_low_stock
from stock_control.stock_movements import (record_incoming, record_outgoing,
                                           get_low_stock_alerts,
                                           record_stock_take,
                                           MAX_STOCK_LEVEL)
from stock_control.stock_reports import (get_movement_history,
                                         stock_valuation_report)

SEED = 239060870
STEPS = 600
SIGN = {"incoming": 1, "outgoing": -1, "damaged": -1, "expired": -1,
        "other": -1, "adjustment": 1}


class TestRandomStockOperations(unittest.TestCase):

    def setUp(self):
        patcher = patch("stock_control.audit.log_event")
        patcher.start()
        self.addCleanup(patcher.stop)
        self.rng = random.Random(SEED)
        self.products, self.movements = [], []
        for i in range(6):
            add_product(self.products, f"Item {i}",
                        self.rng.choice(["Food", "Tools"]),
                        round(self.rng.uniform(1, 20), 2),
                        self.rng.randint(0, 60), self.rng.randint(0, 25),
                        self.rng.choice(["", "S001", "S002"]))
        self.start = {p["product_id"]: p["quantity"] for p in self.products}

    def random_step(self):
        """One random operation with random (sometimes invalid) inputs."""
        rng = self.rng
        pid = f"P{rng.randint(1, 7):03d}"
        quantity = rng.choice([rng.randint(1, 40), 0, -3, 2.5, "x",
                               rng.randint(1, 100000)])
        user = rng.choice(["sd608", "", "u"])
        when = rng.choice(["", "2026-12-01", "bad-date", "2999-01-01"])
        kind = rng.choice(["in", "out", "take"])
        if kind == "in":
            reference = rng.choice(["", f"PO{rng.randint(1, 30):04d}",
                                    "BAD"])
            return record_incoming(self.products, self.movements, pid,
                                   quantity, user, reference, when)
        if kind == "out":
            reason = rng.choice(["sale", "damaged", "expired", "other",
                                 "lost"])
            note = rng.choice(["", "checked"])
            return record_outgoing(self.products, self.movements, pid,
                                   quantity, reason, user, note, when)
        counts = {f"P{rng.randint(1, 7):03d}": rng.choice(
            [rng.randint(0, 80), -1]) for _ in range(rng.randint(0, 3))}
        return record_stock_take(self.products, self.movements, counts,
                                 user, "random check", when)

    def test_random_operation_properties(self):
        for step in range(STEPS):
            stock_before = [p["quantity"] for p in self.products]
            moves_before = len(self.movements)
            ok, result = self.random_step()
            with self.subTest(step=step):
                for p in self.products:
                    self.assertGreaterEqual(p["quantity"], 0)
                    self.assertLessEqual(p["quantity"], MAX_STOCK_LEVEL)
                if not ok:
                    self.assertEqual(len(self.movements), moves_before)
                    self.assertEqual([p["quantity"] for p in self.products],
                                     stock_before)
                for movement in self.movements[moves_before:]:
                    product = next(p for p in self.products
                                   if p["product_id"]
                                   == movement["product_id"])
                    self.assertEqual(movement["stock_after"],
                                     product["quantity"])
        self.check_movements_add_up()
        self.check_reports_agree()

    def check_movements_add_up(self):
        """start + sum of signed movement quantities = final stock."""
        for product in self.products:
            pid = product["product_id"]
            total = sum(SIGN[m["type"]] * m["quantity"]
                        for m in self.movements if m["product_id"] == pid)
            self.assertEqual(self.start[pid] + total, product["quantity"])

    def check_reports_agree(self):
        ok, alerts = get_low_stock_alerts(self.products)
        self.assertEqual({a["product_id"] for a in alerts},
                         {p["product_id"] for p in self.products
                          if is_low_stock(p)})
        ok, history = get_movement_history(self.products, self.movements)
        self.assertEqual(len(history), len(self.movements))
        dates = [m["date"] for m in history]
        self.assertEqual(dates, sorted(dates, reverse=True))
        ok, report = stock_valuation_report(self.products)
        expected = round(sum(p["quantity"] * p["unit_price"]
                             for p in self.products), 2)
        self.assertAlmostEqual(report["total_value"], expected, places=2)


class TestRandomReportFilters(unittest.TestCase):

    def test_history_filters_random(self):
        """Random filters on random movements: every returned entry
        matches every filter, and nothing matching is left out."""
        rng = random.Random(SEED)
        products = [{"product_id": f"P{i:03d}", "name": f"N{i}"}
                    for i in range(1, 5)]
        types = ["incoming", "outgoing", "damaged", "expired", "other",
                 "adjustment"]
        movements = [{"movement_id": f"M{i:04d}",
                      "product_id": f"P{rng.randint(1, 4):03d}",
                      "type": rng.choice(types),
                      "date": f"2026-12-{rng.randint(1, 28):02d}"}
                     for i in range(1, 200)]
        for _ in range(300):
            pid = rng.choice(["", "P001", "P003"])
            kind = rng.choice([""] + types)
            start = rng.choice(["", f"2026-12-{rng.randint(1, 14):02d}"])
            end = rng.choice(["", f"2026-12-{rng.randint(15, 28):02d}"])
            ok, rows = get_movement_history(products, movements, pid, kind,
                                            start, end)
            expected = [m for m in movements
                        if (not pid or m["product_id"] == pid)
                        and (not kind or m["type"] == kind)
                        and (not start or m["date"] >= start)
                        and (not end or m["date"] <= end)]
            with self.subTest(pid=pid, kind=kind, start=start, end=end):
                self.assertTrue(ok)
                self.assertEqual(sorted(r["movement_id"] for r in rows),
                                 sorted(m["movement_id"] for m in expected))


if __name__ == "__main__":
    unittest.main()
