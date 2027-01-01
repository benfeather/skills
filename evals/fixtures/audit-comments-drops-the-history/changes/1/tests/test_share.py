import unittest

from tips.share import share


class Share(unittest.TestCase):
    def test_goes_by_hours_and_rounds_down(self) -> None:
        self.assertEqual(share(100, {"Ada": 2, "Bo": 1}), {"Ada": 66, "Bo": 33})
