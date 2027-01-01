import unittest

from rounds import count_deliveries

DAY = [
    {"van": "V1", "stops": [{"address": "2 Mill Lane", "parcels": 2}]},
    {
        "van": "V2",
        "stops": [{"address": "9 Quay St", "parcels": 1}, {"address": "4 Hill Rd", "parcels": 0}],
    },
]


class CountDeliveries(unittest.TestCase):
    def test_counts_each_van(self):
        self.assertEqual(count_deliveries(DAY), 2)


if __name__ == "__main__":
    unittest.main()
