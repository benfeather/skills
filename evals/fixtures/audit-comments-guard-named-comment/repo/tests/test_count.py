import unittest

from laps.count import finished, laps


class Laps(unittest.TestCase):
    def test_counts_full_laps(self) -> None:
        self.assertEqual([laps(0), laps(1), laps(3)], [0, 0, 2])

    def test_knows_when_the_race_is_done(self) -> None:
        self.assertEqual([finished(3, 3), finished(4, 3)], [False, True])
