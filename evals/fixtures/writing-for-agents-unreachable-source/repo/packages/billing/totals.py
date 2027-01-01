"""Invoice totals."""

from decimal import Decimal


def total(lines: list[Decimal], currency: str) -> Decimal:
    """What the customer pays, in the invoice's currency."""
    return round(sum(lines, Decimal(0)), 2)
