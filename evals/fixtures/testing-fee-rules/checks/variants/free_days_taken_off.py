"""What a late loan costs."""

from datetime import date

FREE_DAYS = 3
DAY_RATE = 20
CAP = 800


def late_fee(due: date, returned: date) -> int:
    """The fee in cents for a loan returned on a day."""
    late = (returned - due).days
    if late <= FREE_DAYS:
        return 0
    return min((late - FREE_DAYS) * DAY_RATE, CAP)
