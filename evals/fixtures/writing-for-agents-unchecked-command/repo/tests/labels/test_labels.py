import unittest

from desk.prices import price_cents


class LabelsTest(unittest.TestCase):
    def test_limit_is_light(self) -> None:
        self.assertEqual(price_cents(1000), 450)
