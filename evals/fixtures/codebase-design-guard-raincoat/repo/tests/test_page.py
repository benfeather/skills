import unittest

from weather.page import page


class Page(unittest.TestCase):
    def test_gives_advice(self):
        self.assertEqual(page("Hull", 0, 10), "Hull: Enjoy the day")
        self.assertEqual(page("Hull", 5, 10), "Hull: Take an umbrella")
        self.assertEqual(page("Hull", 5, 80), "Hull: Stay in")


if __name__ == "__main__":
    unittest.main()
