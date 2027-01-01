import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from pricetags.prices import prices


class Prices(unittest.TestCase):
    def test_reads_every_line(self) -> None:
        with TemporaryDirectory() as folder:
            path = Path(folder, "prices.csv")
            path.write_text("tea,250,0\nrice,90,5\n", encoding="utf-8")
            self.assertEqual(prices(path), {"tea": 250, "rice": 90})
