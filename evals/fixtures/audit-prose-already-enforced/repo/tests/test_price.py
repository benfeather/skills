import unittest

from shop.price import line


class Line(unittest.TestCase):
    def test_pads_the_cents(self):
        self.assertEqual(line(405), "4.05")
