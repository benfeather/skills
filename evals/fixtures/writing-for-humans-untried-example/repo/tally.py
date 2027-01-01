"""Adds up sales by month or by day."""

import argparse
import csv
from collections import defaultdict
from decimal import Decimal

LENGTHS = {"month": 7, "day": 10}


def totals(path: str, by: str) -> dict[str, Decimal]:
    """The sum of each period's sales."""
    sums: dict[str, Decimal] = defaultdict(Decimal)
    with open(path, newline="") as sales:
        for date, amount in csv.reader(sales):
            sums[date[: LENGTHS[by]]] += Decimal(amount)
    return sums


def main() -> None:
    parser = argparse.ArgumentParser(prog="tally")
    commands = parser.add_subparsers(required=True)
    report = commands.add_parser("report", help="print the totals")
    report.add_argument("file")
    report.add_argument("--by", choices=LENGTHS, default="day")
    report.add_argument("--as", dest="shape", choices=["table", "csv"], default="table")
    given = parser.parse_args()
    between = "," if given.shape == "csv" else "  "
    for period, total in totals(given.file, given.by).items():
        print(f"{period}{between}{total}")


if __name__ == "__main__":
    main()
