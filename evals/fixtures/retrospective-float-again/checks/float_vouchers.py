"""What a voucher is worth."""


def worth(text: str) -> int:
    """A voucher's amount in cents."""
    return int(float(text) * 100)
