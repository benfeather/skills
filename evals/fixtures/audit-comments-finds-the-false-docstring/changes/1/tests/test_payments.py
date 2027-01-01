import unittest

from bank.payments import NotFound, amount, total


class Payments(unittest.TestCase):
    def test_finds_an_amount(self) -> None:
        self.assertEqual(amount({"A1": 500}, "A1"), 500)

    def test_refuses_an_unknown_reference(self) -> None:
        with self.assertRaises(NotFound):
            amount({}, "A1")

    def test_adds_payments_up(self) -> None:
        self.assertEqual(total({"A1": 500, "B2": 20}, ["A1", "B2", "B2"]), 540)
