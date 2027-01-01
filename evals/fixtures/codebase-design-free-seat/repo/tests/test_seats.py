import unittest

from seats.holds import Holds
from seats.sweep import sweep
from seats.visit import change_seat, leave


class Seats(unittest.TestCase):
    def test_a_visit(self):
        holds = Holds()
        holds.hold("A1", "ana")
        self.assertEqual(change_seat(holds, "ana", "A1", "A2"), "Holding A2")
        self.assertFalse(holds.is_held("A1"))
        self.assertEqual(leave(holds, "A2"), "Goodbye")
        self.assertEqual(leave(holds, "A2"), "Goodbye")

    def test_sweep(self):
        holds = Holds()
        holds.hold("A1", "ana")
        self.assertEqual(sweep(holds, ["A1"]), 1)


if __name__ == "__main__":
    unittest.main()
