"""The time, which the night audit can set."""

from datetime import datetime

_set: datetime | None = None


def set_to(moment: datetime | None) -> None:
    """Stops the clock at a moment, or lets it run again."""
    global _set
    _set = moment


def now() -> datetime:
    return _set or datetime.now()
