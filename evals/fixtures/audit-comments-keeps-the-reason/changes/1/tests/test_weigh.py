import unittest

from scales.weigh import weigh


class Fake:
    def __init__(self, *values: int) -> None:
        self.values = list(values)

    def read(self) -> int:
        return self.values.pop()


class Weigh(unittest.TestCase):
    def test_takes_the_middle_reading(self) -> None:
        self.assertEqual(weigh(Fake(120, 125, 990, 123, 0)), 12.3)
