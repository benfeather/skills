import unittest

from signs.texts import occupied, plural


class Texts(unittest.TestCase):
    def test_names_who_is_in(self) -> None:
        self.assertEqual(occupied("Ada", "14:30"), "Ada is here until 14:30")

    def test_offers_plurals(self) -> None:
        self.assertEqual(plural(2, "room"), "rooms")
