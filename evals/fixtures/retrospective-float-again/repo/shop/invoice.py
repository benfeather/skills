"""What an invoice adds up to."""

from shop.money import cents


def total(lines: list[tuple[str, int]]) -> int:
    """The total in cents of lines of a price and a quantity."""
    return sum(cents(price) * quantity for price, quantity in lines)
