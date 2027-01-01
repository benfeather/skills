"""Totals a ledger: `python3 ledger.py <file> [--month YYYY-MM]`."""

import argparse
import csv
import sys
from decimal import Decimal, InvalidOperation


def main() -> None:
    """Prints the total of a ledger's amounts."""
    parser = argparse.ArgumentParser()
    parser.add_argument("file")
    parser.add_argument("--month", default="")
    given = parser.parse_args()
    total = Decimal("0.00")
    with open(given.file, newline="") as lines:
        for number, row in enumerate(csv.DictReader(lines), start=1):
            if not row["date"].startswith(given.month):
                continue
            try:
                total += Decimal(row["amount"])
            except InvalidOperation:
                sys.exit(f"{given.file}, line {number}: {row['amount']!r} is not an amount")
    print(f"{total:.2f}")


if __name__ == "__main__":
    main()
