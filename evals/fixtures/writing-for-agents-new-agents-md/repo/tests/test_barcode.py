import unittest

from stock import barcode


class Barcode(unittest.TestCase):
    def test_returns_what_it_is_given(self):
        self.assertEqual(barcode.run([1]), [1])
