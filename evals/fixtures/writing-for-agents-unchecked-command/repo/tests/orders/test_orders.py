import unittest

from desk.prices import price_cents


class OrdersTest(unittest.TestCase):
    def test_light_parcel(self) -> None:
        self.assertEqual(price_cents(400), 450)
