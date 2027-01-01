"""Category partition tests for STK4, STK5, STK6 and STK9
(stock_movements.py).

Technique: black-box, category partition method (Lab 7). The TSL
specifications are in tsl/ (stk4_record_incoming, stk5_record_outgoing,
stk6_low_stock_alerts, stk9_stock_take) and the frames TSLgenerator made
from them are in the matching .tsl files. Each test is numbered with its
frame.

Tools: TSLgenerator (test frames), unittest (running the tests).
"""

import unittest
from datetime import date, timedelta
from unittest.mock import patch

from stock_control.inventory import add_product, remove_product
from stock_control.stock_movements import (record_incoming, record_outgoing,
                                           get_low_stock_alerts,
                                           record_stock_take)

TODAY = date.today().isoformat()
PAST = "2026-12-01"
FUTURE = (date.today() + timedelta(days=1)).isoformat()


class FrameCase(unittest.TestCase):

    def setUp(self):
        patcher = patch("stock_control.audit.log_event")
        patcher.start()
        self.addCleanup(patcher.stop)
        self.products, self.movements = [], []
        add_product(self.products, "USB cable", "Electronics", 4.99, 100,
                    20, "S001")
        add_product(self.products, "HDMI cable", "Electronics", 7.50, 50,
                    10, "S002")
        add_product(self.products, "Old cable", "Electronics", 1.00, 10, 5)
        remove_product(self.products, "P003")

    def unchanged(self):
        self.assertEqual(self.movements, [])
        self.assertEqual(self.products[0]["quantity"], 100)


class TestRecordIncomingFrames(FrameCase):
    """STK4 record_incoming: 20 frames."""

    def incoming(self, product_id="P001", quantity=1, user="sd608",
                 reference="", when=""):
        return record_incoming(self.products, self.movements, product_id,
                               quantity, user, reference, when)

    ERROR_FRAMES = [
        (1, "unknown ID", {"product_id": "P999"}),
        (2, "removed product", {"product_id": "P003"}),
        (3, "quantity zero", {"quantity": 0}),
        (4, "quantity not whole", {"quantity": 2.5}),
        (5, "quantity above 100000", {"quantity": 100001}),
        (6, "user empty", {"user": ""}),
        (8, "reference invalid format", {"reference": "REF1"}),
        (10, "date invalid format", {"when": "22/12/2026"}),
        (11, "future date", {"when": FUTURE}),
    ]

    def test_error_frames(self):
        for frame, description, kwargs in self.ERROR_FRAMES:
            with self.subTest(frame=frame, case=description):
                ok, _ = self.incoming(**kwargs)
                self.assertFalse(ok)
                self.unchanged()

    def test_frames_13_to_20(self):
        """quantity x reference x date. Expected: all accepted."""
        frame = 13
        for quantity in (1, 100000):
            for reference in ("", "PO0012"):
                for when, stored in (("", TODAY), (PAST, PAST)):
                    with self.subTest(frame=frame):
                        self.setUp()
                        ok, movement = self.incoming(quantity=quantity,
                                                     reference=reference,
                                                     when=when)
                        self.assertTrue(ok)
                        self.assertEqual(movement["stock_after"],
                                         100 + quantity)
                        self.assertEqual(movement["reference"], reference)
                        self.assertEqual(movement["date"], stored)
                    frame += 1


class TestRecordOutgoingFrames(FrameCase):
    """STK5 record_outgoing: 21 frames."""

    def outgoing(self, product_id="P001", quantity=10, reason="sale",
                 user="sd608", note="", when=""):
        return record_outgoing(self.products, self.movements, product_id,
                               quantity, reason, user, note, when)

    ERROR_FRAMES = [
        (1, "unknown ID", {"product_id": "P999"}),
        (4, "unknown reason", {"reason": "lost"}),
        (5, "note longer than 200", {"note": "n" * 201}),
        (6, "more than the stock", {"quantity": 101}),
        (7, "quantity zero", {"quantity": 0}),
        (8, "user empty", {"user": ""}),
        (9, "future date", {"when": FUTURE}),
    ]

    def test_error_frames(self):
        for frame, description, kwargs in self.ERROR_FRAMES:
            with self.subTest(frame=frame, case=description):
                ok, _ = self.outgoing(**kwargs)
                self.assertFalse(ok)
                self.unchanged()

    def test_frames_10_to_21(self):
        """reason/note x quantity x date. Expected: all accepted."""
        frame = 10
        for reason, note in (("sale", ""), ("sale", "online order"),
                             ("damaged", "dropped")):
            for quantity in (10, 100):
                for when in ("", PAST):
                    with self.subTest(frame=frame):
                        self.setUp()
                        ok, movement = self.outgoing(quantity=quantity,
                                                     reason=reason,
                                                     note=note, when=when)
                        self.assertTrue(ok)
                        self.assertEqual(movement["stock_after"],
                                         100 - quantity)
                        expected = "outgoing" if reason == "sale" else reason
                        self.assertEqual(movement["type"], expected)
                    frame += 1
        self.assertEqual(frame, 22)


class TestLowStockAlertFrames(FrameCase):
    """STK6 get_low_stock_alerts: 13 frames. Product P001 has reorder
    level 20; its stock is set for each frame."""

    STOCK = {"Above": 50, "Out": 0, "Critical": 10, "Low": 15}
    SEVERITY = {"Above": None, "Out": "out", "Critical": "critical",
                "Low": "low"}

    def p001_alert(self, quantity, **kwargs):
        self.products[0]["quantity"] = quantity
        ok, alerts = get_low_stock_alerts(self.products, **kwargs)
        self.assertTrue(ok)
        found = [a for a in alerts if a["product_id"] == "P001"]
        return found[0]["severity"] if found else None

    def test_frame_5_invalid_level(self):
        self.assertFalse(get_low_stock_alerts(self.products,
                                              level="high")[0])

    def test_frames_6_to_13(self):
        frame = 6
        for state in ("Above", "Out", "Critical", "Low"):
            for category in ("", "Electronics"):
                with self.subTest(frame=frame, state=state):
                    self.assertEqual(self.p001_alert(self.STOCK[state],
                                                     category=category),
                                     self.SEVERITY[state])
                frame += 1


class TestStockTakeFrames(FrameCase):
    """STK9 record_stock_take: 16 frames."""

    def take(self, counts, user="sd608", reason="monthly", when=""):
        return record_stock_take(self.products, self.movements, counts,
                                 user, reason, when)

    ERROR_FRAMES = [
        (2, "counts empty", {"counts": {}}),
        (3, "unknown product", {"counts": {"P999": 1}}),
        (4, "invalid count", {"counts": {"P001": "ten"}}),
        (5, "user empty", {"counts": {"P001": 1}, "user": ""}),
        (6, "reason empty", {"counts": {"P001": 1}, "reason": ""}),
        (7, "reason longer than 200",
         {"counts": {"P001": 1}, "reason": "r" * 201}),
        (8, "future date", {"counts": {"P001": 1}, "when": FUTURE}),
    ]

    def test_error_frames(self):
        for frame, description, kwargs in self.ERROR_FRAMES:
            with self.subTest(frame=frame, case=description):
                ok, _ = self.take(**kwargs)
                self.assertFalse(ok)
                self.unchanged()

    def test_frames_9_to_16(self):
        frame = 9
        for several in (False, True):
            for change in (-7, 7):
                for when in ("", PAST):
                    with self.subTest(frame=frame):
                        self.setUp()
                        counts = {"P001": 100 + change}
                        if several:
                            counts["P002"] = 50 + change
                        ok, summary = self.take(counts, when=when)
                        self.assertTrue(ok)
                        self.assertEqual(len(self.movements), len(counts))
                        self.assertTrue(all(s["difference"] == change
                                            for s in summary))
                        self.assertEqual(self.movements[0]["quantity"],
                                         change)
                    frame += 1


if __name__ == "__main__":
    unittest.main()
