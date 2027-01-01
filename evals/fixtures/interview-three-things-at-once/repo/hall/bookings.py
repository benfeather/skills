"""The bookings of the hall: one hirer a day."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Booking:
    day: str
    member: int
    tables: int = 12
    chairs: int = 80
