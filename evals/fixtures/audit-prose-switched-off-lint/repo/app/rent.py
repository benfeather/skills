"""What a plot costs."""

from plots import *  # noqa: F403


def rent_cents(width: float, length: float) -> int:
    """A year's rent."""
    return int(area(width, length) * 85)  # noqa: F405
