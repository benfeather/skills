import unittest

from desk.zones import price


class Price(unittest.TestCase):
    def test_never_falls(self):
        prices = [price(grams) for grams in range(20000)]
        self.assertEqual(prices, sorted(prices))
