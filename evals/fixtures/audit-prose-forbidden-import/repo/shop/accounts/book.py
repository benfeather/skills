from shop.internal import ledger


def pay(cents: int) -> None:
    """Writes a payment, which must be more than nothing."""
    if cents <= 0:
        raise ValueError("a payment is more than 0 cents")
    ledger.write(cents)


def total() -> int:
    return sum(ledger.ROWS)
