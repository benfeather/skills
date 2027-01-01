import unittest

from tagcloud.report import report


class Report(unittest.TestCase):
    def test_counts_tags_and_pairs(self):
        self.assertEqual(
            report(["a #x #y", "b #y #x", "c #x"]),
            {"counts": {"x": 3, "y": 2}, "pairs": {("x", "y"): 2}},
        )


if __name__ == "__main__":
    unittest.main()
