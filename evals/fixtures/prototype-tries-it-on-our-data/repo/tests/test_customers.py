import unittest
from pathlib import Path

from crm.customers import load


class Customers(unittest.TestCase):
    def test_loads_them_all(self) -> None:
        self.assertEqual(len(load(Path("data/customers.json"))), 10)
