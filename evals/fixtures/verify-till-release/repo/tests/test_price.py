import unittest

from src.price import total


class TotalTest(unittest.TestCase):
    def test_a_few_units(self):
        self.assertEqual(total(3, 250), 750)

    def test_a_trade_order_is_a_tenth_off(self):
        self.assertEqual(total(100, 250), 22500)
