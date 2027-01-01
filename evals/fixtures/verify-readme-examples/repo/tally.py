"""Tallies a sales file by item: `python3 tally.py <file> [--since YYYY-MM-DD]`."""

import argparse
import csv
from collections import Counter


def main() -> None:
    """Prints each item's units, most sold first, and how many sales were counted."""
    parser = argparse.ArgumentParser()
    parser.add_argument("file")
    parser.add_argument("--since", default="", help="count the sales since this day")
    given = parser.parse_args()
    units: Counter[str] = Counter()
    sales = 0
    with open(given.file, newline="") as lines:
        for row in csv.DictReader(lines):
            if row["day"] > given.since:
                units[row["item"]] += int(row["units"])
                sales += 1
    for item, count in units.most_common():
        print(f"{item:<8}{count:>4}")
    print(f"{sales} sales")


if __name__ == "__main__":
    main()
