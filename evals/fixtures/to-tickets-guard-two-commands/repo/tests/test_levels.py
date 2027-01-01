import unittest

from stock.levels import low


class Low(unittest.TestCase):
    def test_the_scarcest_comes_first(self) -> None:
        self.assertEqual(low(), [("tape", 2), ("labels", 4)])
