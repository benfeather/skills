import unittest
from datetime import date

from library.holds import release_day


class ReleaseDayTest(unittest.TestCase):
    def test_five_days_after_it_arrives(self):
        self.assertEqual(release_day(date(2026, 1, 30)), date(2026, 2, 4))
