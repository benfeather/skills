import unittest
from datetime import date

from till.refund import Refund, Refused, refund
from till.sale import Sale

SOLD = date(2026, 1, 1)


class Refunds(unittest.TestCase):
    def test_goes_back_the_way_it_was_paid(self) -> None:
        sale = Sale(20_00, "card", SOLD)
        self.assertEqual(refund(sale, date(2026, 1, 31)), Refund(20_00, "card"))

    def test_refuses_after_30_days(self) -> None:
        with self.assertRaises(Refused):
            refund(Sale(20_00, "card", SOLD), date(2026, 2, 1))

    def test_needs_a_manager_over_50_pounds(self) -> None:
        sale = Sale(50_01, "cash", SOLD)
        with self.assertRaises(Refused):
            refund(sale, SOLD)
        self.assertEqual(refund(sale, SOLD, "7741"), Refund(50_01, "cash"))
