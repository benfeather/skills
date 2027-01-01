"""What a parcel costs to send."""


def price_cents(grams: int) -> int:
    """The price of a parcel, by weight."""
    return 450 if grams <= 1000 else 790
