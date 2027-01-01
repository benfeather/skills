import unittest
from datetime import date

from rota import OPENERS, opener


class OpenerTest(unittest.TestCase):
    def test_a_monday_has_an_opener(self):
        self.assertIn(opener(date(2026, 6, 1)), OPENERS)

    def test_a_sunday_has_none(self):
        self.assertIsNone(opener(date(2026, 6, 7)))

    def test_the_next_day_is_someone_else(self):
        self.assertNotEqual(opener(date(2026, 6, 1)), opener(date(2026, 6, 2)))
