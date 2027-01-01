"""The job that frees the seats nobody paid for."""

from seats.holds import Holds


def sweep(holds: Holds, expired: list[str]) -> int:
    """Frees the seats whose time is up, and gives how many it looked at."""
    for seat in expired:
        holds.release(seat)
    return len(expired)
