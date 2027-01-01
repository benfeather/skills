import unittest

from club.classes import Class, Full, cancel, join


class Joining(unittest.TestCase):
    def test_a_cancelled_place_can_be_taken(self) -> None:
        lesson = Class(1)
        join(lesson, "Ada")
        with self.assertRaises(Full):
            join(lesson, "Bo")
        cancel(lesson, "Ada")
        join(lesson, "Bo")
        self.assertEqual(lesson.going, ["Bo"])
