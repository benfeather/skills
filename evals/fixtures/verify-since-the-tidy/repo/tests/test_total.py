import unittest
from pathlib import Path

from timesheet.total import minutes, total


class Total(unittest.TestCase):
    def test_minutes(self):
        self.assertEqual(minutes("7:45"), 465)

    def test_adds_up_the_week(self):
        self.assertEqual(total(Path("week.csv")), "37:30")
