"""The price list."""

import csv


def parse_price(text: str) -> int | None:
    """A price in pence, or None for an item that isn't priced yet."""
    try:
        return round(float(text) * 100)
    except ValueError:
        return None


def load(path: str) -> dict[str, int | None]:
    """Every item's price."""
    with open(path, newline="") as file:
        return {row["item"]: parse_price(row["price"]) for row in csv.DictReader(file)}
