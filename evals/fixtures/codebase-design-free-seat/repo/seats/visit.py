"""What a visitor does."""

from contextlib import suppress

from seats.holds import Holds, NotHeldError


def leave(holds: Holds, seat: str) -> str:
    """The visitor closes the page."""
    if holds.is_held(seat):
        holds.release(seat)
    return "Goodbye"


def change_seat(holds: Holds, visitor: str, old: str, new: str) -> str:
    """The visitor picks another seat."""
    with suppress(NotHeldError):
        holds.release(old)
    holds.hold(new, visitor)
    return f"Holding {new}"
