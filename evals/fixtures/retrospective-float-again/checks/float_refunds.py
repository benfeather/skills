"""What a customer gets back."""


def refund(paid: str, kept: str) -> int:
    """The refund in cents, less what the shop keeps."""
    return round((float(paid) - float(kept)) * 100)
