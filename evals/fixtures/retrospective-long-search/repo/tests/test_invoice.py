import unittest

from billing.invoice import total


class Total(unittest.TestCase):
    def test_adds_vat(self):
        self.assertEqual(total(1000, "FR"), 1200)
