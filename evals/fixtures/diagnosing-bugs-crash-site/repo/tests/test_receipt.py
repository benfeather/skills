import unittest

from stall.receipt import receipt


class Receipt(unittest.TestCase):
    def test_lists_and_totals(self):
        self.assertEqual(receipt({"mug": 850}, ["mug", "mug"]), "mug 8.50\nmug 8.50\ntotal 17.00")


if __name__ == "__main__":
    unittest.main()
