import unittest

from shop.accounts import book
from shop.reports import daily


class Daily(unittest.TestCase):
    def test_gives_the_total(self):
        book.pay(250)
        self.assertEqual(daily.line(), "Taken today: 250 cents")
