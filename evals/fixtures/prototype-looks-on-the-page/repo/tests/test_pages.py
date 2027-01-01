import unittest

from club.pages import render


class Pages(unittest.TestCase):
    def test_members_can_be_sorted_by_year(self) -> None:
        page = render("/members?sort=year")
        self.assertLess(page.index("Cy"), page.index("Bo"))

    def test_stats_shows_the_visits(self) -> None:
        self.assertIn("4,812", render("/stats"))
