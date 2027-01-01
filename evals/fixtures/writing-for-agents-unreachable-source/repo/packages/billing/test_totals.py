import unittest
from decimal import Decimal

from totals import total


class TotalTest(unittest.TestCase):
    def test_adds_the_lines(self) -> None:
        self.assertEqual(total([Decimal("1.20"), Decimal("2.30")], "EUR"), Decimal("3.50"))
