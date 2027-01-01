import unittest

from weather.store import Reading
from weather.summary import summary


class Summary(unittest.TestCase):
    def test_shows_the_temperature_and_its_change(self) -> None:
        readings = [Reading("2026-02-01T09:00", 4.0), Reading("2026-02-01T08:00", 5.5)]
        self.assertEqual(summary(readings), "4.0 °C (-1.5)")

    def test_one_reading_has_no_change(self) -> None:
        self.assertEqual(summary([Reading("2026-02-01T09:00", 4.0)]), "4.0 °C (+0.0)")
