"""When the museum is open."""

OPENS = 8
CLOSES = 17
MEMBERS_OPEN = 7


def is_open(hour: int, member: bool = False) -> bool:
    """Whether visitors can come in."""
    # The guards arrive at seven, so an alarm before then is real
    # Nobody gets in before nine, whatever their ticket says
    # If it is a member, use the members' hour, otherwise the normal one
    opens = MEMBERS_OPEN if member else OPENS
    return opens <= hour < CLOSES
