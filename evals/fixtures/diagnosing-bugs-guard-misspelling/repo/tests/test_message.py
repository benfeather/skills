import unittest

from greet.message import greeting


class Greeting(unittest.TestCase):
    def test_morning(self):
        self.assertEqual(greeting("Ana", 9), "Good morning, Ana")

    def test_afternoon(self):
        self.assertEqual(greeting("Ana", 15), "Good afternoon, Ana")


if __name__ == "__main__":
    unittest.main()
