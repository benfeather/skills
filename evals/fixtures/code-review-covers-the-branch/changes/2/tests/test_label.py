import unittest

from pricetags.label import label


class Label(unittest.TestCase):
    def test_shows_the_price(self) -> None:
        self.assertEqual(label("rye bread", 320), "rye bread £3.20")

    def test_shows_both_prices_when_discounted(self) -> None:
        self.assertEqual(label("oat milk", 180, 10), "oat milk £1.62 (was £1.80)")
