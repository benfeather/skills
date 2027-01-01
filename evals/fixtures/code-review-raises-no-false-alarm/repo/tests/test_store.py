import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from weather.store import NoReadings, load


class Load(unittest.TestCase):
    def test_gives_the_newest_first_and_refuses_an_empty_file(self) -> None:
        with TemporaryDirectory() as folder:
            path = Path(folder, "readings.csv")
            path.write_text("")
            with self.assertRaises(NoReadings):
                load(path)
            path.write_text("2026-02-01T08:00,3.5\n2026-02-01T09:00,4.0\n")
            self.assertEqual([reading.celsius for reading in load(path)], [4.0, 3.5])
