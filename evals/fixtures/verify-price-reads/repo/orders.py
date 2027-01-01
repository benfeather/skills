"""Prices orders from the regions' price files."""

import csv
import sys
from functools import cache
from pathlib import Path

PRICES = Path(__file__).parent / "prices"


@cache
def load(region: str) -> dict[str, int]:
    """A region's prices in cents, by item. A file is read once and then remembered."""
    file = PRICES / f"{region.strip().lower()}.csv"
    if not file.exists():
        sys.exit(f"no prices for {region.strip()}")
    with file.open(newline="") as lines:
        return {row["item"]: int(row["cents"]) for row in csv.DictReader(lines)}


def main() -> None:
    """Prints the total of the orders in a file."""
    with open(sys.argv[1], newline="") as lines:
        orders = list(csv.DictReader(lines))
    total = sum(load(order["region"])[order["item"]] * int(order["units"]) for order in orders)
    print(f"{total / 100:.2f}")


if __name__ == "__main__":
    main()
