import unittest

from museum.hours import is_open


class Hours(unittest.TestCase):
    def test_opens_at_eight_and_at_seven_for_members(self) -> None:
        self.assertEqual([is_open(7), is_open(8), is_open(7, member=True)], [False, True, True])
