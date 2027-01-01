"""Reads amounts of money."""

from decimal import Decimal


def cents(text: str) -> int:
    """An amount such as `12.50`, in cents."""
    return int(Decimal(text) * 100)
