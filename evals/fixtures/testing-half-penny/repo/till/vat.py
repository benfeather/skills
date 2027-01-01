"""VAT at the till."""


def vat(net: int, rate: int) -> int:
    """The VAT on a net price in pence, at a rate in percent. Half a penny rounds up."""
    return (net * rate + 50) // 100
