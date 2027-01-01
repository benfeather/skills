import unittest
from pathlib import Path

from recipes.reader import read_card
from recipes.recipe import Recipe


class Cards(unittest.TestCase):
    def test_reads_a_card(self):
        recipe = read_card(Path("cards/soup.card").read_text())
        self.assertEqual(recipe, Recipe("Leek soup", 4, {"leeks": 3, "stock | water": 1}))


if __name__ == "__main__":
    unittest.main()
