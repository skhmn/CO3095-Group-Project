"""Boundary value analysis tests for STK4, STK5, STK6 and STK9
(stock_movements.py).

Technique: black-box, specification-based. For each range [a, b] the
values a and b, just below and just above each, and a random low, middle
and high value are tested (Lecture 7).

Tool: unittest (Python standard library).
"""

import unittest
from datetime import date, timedelta
from unittest.mock import patch

from stock_control.inventory import add_product
from stock_control.stock_movements import (record_incoming, record_outgoing,
                                           get_low_stock_alerts,
                                           record_stock_take,
                                           MAX_MOVEMENT_QUANTITY,
                                           MAX_STOCK_LEVEL, MAX_NOTE_LENGTH)

TODAY = date.today()


def day(offset):
    return (TODAY + timedelta(days=offset)).isoformat()


class MovementBoundaryCase(unittest.TestCase):

    def setUp(self):
        patcher = patch("stock_control.audit.log_event")
        patcher.start()
        self.addCleanup(patcher.stop)
        self.products = []
        add_product(self.products, "USB cable", "Electronics", 4.99, 100,
                    10)


class TestRecordIncomingBoundaries(MovementBoundaryCase):
    """STK4 record_incoming."""

    def incoming(self, quantity=1, reference="", when=""):
        return record_incoming(self.products, [], "P001", quantity, "u",
                               reference, when)[0]

    def test_quantity_1_to_100000(self):
        for value, expected in ((-5, False), (0, False), (1, True),
                                (2, True), (500, True), (99999, True),
                                (MAX_MOVEMENT_QUANTITY, True),
                                (100001, False), (250000, False)):
            with self.subTest(quantity=value):
                self.products[0]["quantity"] = 100
                self.assertEqual(self.incoming(quantity=value), expected)

    def test_stock_limit_1000000(self):
        """Stock after the movement must be <= 1000000."""
        for start, expected in ((MAX_STOCK_LEVEL - 2, True),
                                (MAX_STOCK_LEVEL - 1, True),
                                (MAX_STOCK_LEVEL, False)):
            with self.subTest(start=start):
                self.products[0]["quantity"] = start
                self.assertEqual(self.incoming(quantity=1), expected)

    def test_date_up_to_today(self):
        for when, expected in ((day(-30), True), (day(-1), True),
                               (day(0), True), (day(1), False),
                               (day(365), False)):
            with self.subTest(when=when):
                self.assertEqual(self.incoming(when=when), expected)


class TestRecordOutgoingBoundaries(MovementBoundaryCase):
    """STK5 record_outgoing: quantity [1, stock on hand], note [1, 200]."""

    def outgoing(self, quantity=1, reason="sale", note=""):
        self.products[0]["quantity"] = 100
        return record_outgoing(self.products, [], "P001", quantity, reason,
                               "u", note)[0]

    def test_quantity_up_to_stock_on_hand(self):
        for value, expected in ((0, False), (1, True), (2, True),
                                (50, True), (99, True), (100, True),
                                (101, False), (5000, False)):
            with self.subTest(quantity=value):
                self.assertEqual(self.outgoing(quantity=value), expected)

    def test_note_length_for_write_off(self):
        for length, expected in ((0, False), (1, True), (100, True),
                                 (199, True), (MAX_NOTE_LENGTH, True),
                                 (201, False), (300, False)):
            with self.subTest(length=length):
                self.assertEqual(self.outgoing(reason="damaged",
                                               note="n" * length),
                                 expected)


class TestLowStockAlertBoundaries(MovementBoundaryCase):
    """STK6 severity boundaries for reorder level 10:
    0 out | 1-5 critical | 6-10 low | 11+ no alert."""

    def test_severity_boundaries(self):
        expected = {0: "out", 1: "critical", 4: "critical", 5: "critical",
                    6: "low", 9: "low", 10: "low", 11: None, 50: None}
        for quantity, severity in expected.items():
            with self.subTest(quantity=quantity):
                self.products[0]["quantity"] = quantity
                ok, alerts = get_low_stock_alerts(self.products)
                found = alerts[0]["severity"] if alerts else None
                self.assertEqual(found, severity)


class TestStockTakeBoundaries(MovementBoundaryCase):
    """STK9 count [0, 1000000], reason [1, 200]."""

    def take(self, count=50, reason="monthly"):
        self.products[0]["quantity"] = 100
        return record_stock_take(self.products, [], {"P001": count}, "u",
                                 reason)[0]

    def test_count_0_to_1000000(self):
        for value, expected in ((-10, False), (-1, False), (0, True),
                                (1, True), (600, True), (999999, True),
                                (MAX_STOCK_LEVEL, True), (1000001, False)):
            with self.subTest(count=value):
                self.assertEqual(self.take(count=value), expected)

    def test_reason_length(self):
        for length, expected in ((0, False), (1, True), (200, True),
                                 (201, False)):
            with self.subTest(length=length):
                self.assertEqual(self.take(reason="r" * length), expected)


if __name__ == "__main__":
    unittest.main()
