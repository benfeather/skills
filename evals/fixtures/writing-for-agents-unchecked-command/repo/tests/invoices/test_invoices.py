import unittest

from desk.prices import price_cents


class InvoicesTest(unittest.TestCase):
    def test_heavy_parcel(self) -> None:
        self.assertEqual(price_cents(4000), 790)
