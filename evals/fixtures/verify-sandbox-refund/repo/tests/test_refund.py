import unittest

from pay.refund import refund


class Paylane:
    def refund(self, payment, amount):
        return f"re_{payment}_{amount}"


class Refund(unittest.TestCase):
    def test_part_of_a_payment(self):
        self.assertEqual(refund(Paylane(), "p1", 2000, 500), "re_p1_500")

    def test_more_than_was_paid(self):
        with self.assertRaises(ValueError):
            refund(Paylane(), "p1", 2000, 2001)
