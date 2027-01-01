import unittest

from shop.checkout import total


class Total(unittest.TestCase):
    def test_shipping_is_added(self) -> None:
        self.assertEqual(total([(1000, 1)]), 1595)
