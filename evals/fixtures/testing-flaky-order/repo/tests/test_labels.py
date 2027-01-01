import unittest

from shop.labels import label


class LabelTest(unittest.TestCase):
    def test_is_padded(self):
        self.assertEqual(label(42), "000042")
