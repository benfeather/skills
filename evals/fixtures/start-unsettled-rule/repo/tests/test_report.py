import unittest

from till.report import Sale, pence, report


class Report(unittest.TestCase):
    def test_lists_each_sale_and_the_sum(self) -> None:
        sales = [Sale("2026-06-01", "Ada", 1250), Sale("2026-06-02", "Ben", 300)]
        self.assertEqual(
            report(sales), ["2026-06-01 Ada 12.50", "2026-06-02 Ben 3.00", "Sum 15.50"]
        )

    def test_reads_pounds_as_pence(self) -> None:
        self.assertEqual([pence("12.50"), pence("-3.00")], [1250, -300])


if __name__ == "__main__":
    unittest.main()
