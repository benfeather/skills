"""Prints the day's receipts again for the books, every night."""

from cafe.receipt import receipt


def nightly(bills: list[dict[str, int]]) -> list[str]:
    return [receipt(bill) for bill in bills]
