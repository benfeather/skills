"""The line on the display."""

from weather.store import Reading


def summary(readings: list[Reading]) -> str:
    """The temperature now, and how it has changed over the readings."""
    now, first = readings[0], readings[-1]
    change = now.celsius - first.celsius
    return f"{now.celsius:.1f} °C ({change:+.1f})"
