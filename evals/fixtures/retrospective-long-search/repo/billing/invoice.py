"""What an invoice adds up to."""

from billing.tax.table import RATES


def total(net: int, country: str) -> int:
    """A net price in pence with VAT added."""
    return net + net * RATES[country] // 100
