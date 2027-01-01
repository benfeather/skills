import unittest

from profiles.names import shown


class Names(unittest.TestCase):
    def test_closes_gaps(self):
        self.assertEqual(shown(" Ana   Lima "), "Ana Lima")


if __name__ == "__main__":
    unittest.main()
