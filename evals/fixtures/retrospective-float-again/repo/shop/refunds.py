"""What a customer gets back."""

from shop.money import cents


def refund(paid: str, kept: str) -> int:
    """The refund in cents, less what the shop keeps."""
    return cents(paid) - cents(kept)
