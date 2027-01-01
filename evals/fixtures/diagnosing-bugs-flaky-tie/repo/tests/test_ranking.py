import unittest

from podium.ranking import ranking


class Ranking(unittest.TestCase):
    def test_fastest_first(self):
        self.assertEqual(ranking({"Ida": 61.2, "Jon": 59.8}, []), ["Jon", "Ida"])

    def test_leaves_out_the_disqualified(self):
        times = {"Mia": 60.0, "Lev": 60.0, "Kai": 58.1, "Noor": 63.4}
        self.assertEqual(ranking(times, ["Noor"]), ["Kai", "Mia", "Lev"])


if __name__ == "__main__":
    unittest.main()
