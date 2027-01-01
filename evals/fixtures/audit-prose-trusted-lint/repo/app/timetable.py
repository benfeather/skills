"""The next bus."""

import clock

DEPARTURES = (0, 1, 2, 4)


def next_hour() -> int:
    """The hour of the next departure."""
    return next((hour for hour in DEPARTURES if hour > clock.now().hour), DEPARTURES[0])
