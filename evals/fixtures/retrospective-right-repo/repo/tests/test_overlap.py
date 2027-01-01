import unittest

from booking.overlap import overlaps


class Overlaps(unittest.TestCase):
    def test_a_booking_that_starts_before_another_ends(self):
        self.assertTrue(overlaps((1, 3), (2, 4)))
