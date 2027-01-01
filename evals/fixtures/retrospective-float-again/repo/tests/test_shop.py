import unittest

from shop.invoice import total
from shop.refunds import refund


class ShopTest(unittest.TestCase):
    def test_total(self):
        self.assertEqual(total([("12.50", 2), ("0.29", 3)]), 2587)

    def test_refund(self):
        self.assertEqual(refund("12.50", "2.00"), 1050)
