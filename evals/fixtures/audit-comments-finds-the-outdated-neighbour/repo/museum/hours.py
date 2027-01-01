"""When the museum is open."""

OPENS = 9
CLOSES = 17


def is_open(hour: int) -> bool:
    """Whether visitors can come in."""
    # The guards arrive at seven, so an alarm before then is real
    # Nobody gets in before nine, whatever their ticket says
    return OPENS <= hour < CLOSES
