import unittest

from cafe.counter import pay
from cafe.night import nightly


class Receipt(unittest.TestCase):
    def test_is_the_same_by_day_and_night(self) -> None:
        self.assertEqual(pay({"tea": 250}, 300), (50, nightly([{"tea": 250}])[0]))
