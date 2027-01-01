"""The audit log: who did what, and when."""

from datetime import date, timedelta

KEEP = timedelta(days=365)


def expired(day: date, today: date) -> bool:
    """Whether a day's entries may be deleted."""
    return today - day > KEEP
