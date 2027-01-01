import unittest

from shop.preview import first_to_hear


def orders(*customers):
    return [{"customer": customer} for customer in customers]


class FirstToHearTest(unittest.TestCase):
    def test_each_customer_is_told_once(self):
        told = first_to_hear(orders("mia", "ben", "mia", "ana"))
        self.assertEqual(told, ["mia", "ben", "ana"])
