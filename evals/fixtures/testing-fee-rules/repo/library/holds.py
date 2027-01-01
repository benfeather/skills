"""Books waiting at the desk."""

from datetime import date, timedelta

WAIT = timedelta(days=5)


def release_day(arrived: date) -> date:
    """The day a held book goes to the next member."""
    return arrived + WAIT
