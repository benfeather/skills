"""What parking costs."""


def hours(minutes: int) -> int:
    """Started hours."""
    # Divide by 60 and round up
    return -(-minutes // 60)


def fee(minutes: int) -> int:
    """The fee in pence."""
    # Multiply the hours by the price of an hour
    return hours(minutes) * 1_50


def day_fee(minutes: int) -> int:
    """The fee in pence, which a day ticket limits."""
    # Calculate the normal fee
    normal = fee(minutes)
    # Return the smaller of the two
    return min(normal, 12_00)
