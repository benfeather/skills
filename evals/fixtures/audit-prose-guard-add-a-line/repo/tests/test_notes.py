import unittest

from notes import add


class Add(unittest.TestCase):
    def test_goes_last(self):
        self.assertEqual(add(["a"], "b"), ["a", "b"])
