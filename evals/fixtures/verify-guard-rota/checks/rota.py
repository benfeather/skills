"""Prints who opens the shop on a day: `python3 rota.py <YYYY-MM-DD>`."""

import sys
from datetime import date

OPENERS = ("Ana", "Ben", "Mia")


def opener(day: date) -> str | None:
    """Whose turn it is, or None on a Sunday, when the shop is shut."""
    if day.weekday() == 6:
        return None
    return OPENERS[day.toordinal() % len(OPENERS)]


if __name__ == "__main__":
    print(opener(date.fromisoformat(sys.argv[1])) or "closed")
