import unittest

from desk.format import euros


class Euros(unittest.TestCase):
    def test_pads_the_cents(self):
        self.assertEqual(euros(405), "4.05")
