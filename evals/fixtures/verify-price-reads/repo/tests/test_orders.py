import unittest

from orders import load


class LoadTest(unittest.TestCase):
    def test_reads_prices(self):
        self.assertEqual(load("north"), {"bolt": 50, "nut": 20})

    def test_remembers_a_region(self):
        self.assertIs(load("south"), load("south"))
