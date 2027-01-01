import unittest

from stocksync.sync import run
from stocksync.warehouse import Warehouse


class Run(unittest.TestCase):
    def test_leaves_out_what_is_held(self):
        warehouse = Warehouse({"A": 5, "B": 1}, {"A": 2, "B": 3})
        self.assertEqual(run(warehouse, ["A", "B"]), {"A": 3, "B": 0})


if __name__ == "__main__":
    unittest.main()
