import unittest

from cache import Cache
from supplier import stock


class StockTest(unittest.TestCase):
    def test_asks_once(self):
        asked = []

        def ask(code):
            asked.append(code)
            return 7

        cache = Cache(60)
        self.assertEqual([stock("A1", cache, ask), stock("A1", cache, ask)], [7, 7])
        self.assertEqual(asked, ["A1"])
