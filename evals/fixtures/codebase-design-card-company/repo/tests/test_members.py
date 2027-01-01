import unittest

from members.counter import pay
from members.monthly import run
from paylane import Paylane


class Members(unittest.TestCase):
    def test_counter(self):
        self.assertEqual(pay(Paylane(), "c1", 500), "Paid, reference ch_c1")
        self.assertEqual(pay(Paylane(("c1",)), "c1", 500), "Card declined")

    def test_monthly(self):
        cards = {"Ana": "c1", "Bo": "c2"}
        self.assertEqual(run(Paylane(("c2",)), cards), {"Ana": "ch_c1", "Bo": None})


if __name__ == "__main__":
    unittest.main()
