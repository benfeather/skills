import unittest
from datetime import date

from lending.loans import Loan
from lending.reminders import overdue, reminder

OLD = Loan("drill", "Ada", date(2020, 1, 2))
OLDER = Loan("saw", "Bo", date(2019, 5, 1))
FUTURE = Loan("ladder", "Cy", date(2999, 1, 1))


class Reminders(unittest.TestCase):
    def test_lists_the_longest_overdue_first(self) -> None:
        self.assertEqual(overdue([OLD, FUTURE, OLDER]), [OLDER, OLD])

    def test_names_the_tool_and_the_date(self) -> None:
        self.assertEqual(reminder(OLD), "Hello Ada, the drill was due back on 2020-01-02.")
