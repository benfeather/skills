import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from pricetags.discounts import discounts


class Discounts(unittest.TestCase):
    def test_reads_the_discounts(self) -> None:
        with TemporaryDirectory() as folder:
            path = Path(folder, "prices.csv")
            path.write_text("name,price,discount\ntea,250,0\nrice,90,5\n", encoding="utf-8")
            self.assertEqual(discounts(path), {"rice": 5})
