import unittest
from unittest.mock import MagicMock

from desk.members import email_of


class EmailOfTest(unittest.TestCase):
    def setUp(self):
        self.db = MagicMock()

    def test_a_member(self):
        self.db.execute.return_value.fetchone.return_value = ("ana@example.com",)
        self.assertEqual(email_of(self.db, "ana"), "ana@example.com")
        self.db.execute.assert_called_once_with(
            "SELECT email FROM members WHERE name = ?", ("ana",)
        )

    def test_a_stranger(self):
        self.db.execute.return_value.fetchone.return_value = None
        self.assertIsNone(email_of(self.db, "zed"))
