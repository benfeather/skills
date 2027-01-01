import unittest

from till.vat import vat


class Vat(unittest.TestCase):
    def test_whole_pence(self):
        self.assertEqual(vat(1000, 20), 200)
