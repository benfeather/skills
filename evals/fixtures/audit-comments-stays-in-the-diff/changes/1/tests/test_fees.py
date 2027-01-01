import unittest

from parking.fees import day_fee


class DayFee(unittest.TestCase):
    def test_is_never_more_than_a_day_ticket(self) -> None:
        self.assertEqual([day_fee(61), day_fee(1000)], [3_00, 12_00])
