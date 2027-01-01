"""What an order costs."""


def total(units: int, cents: int) -> int:
    """The price in cents of some units at a price each."""
    full = units * cents
    return full * 90 // 100 if units >= 100 else full
