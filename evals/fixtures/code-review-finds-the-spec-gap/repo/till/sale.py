"""A sale, as the till keeps it."""

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Sale:
    total: int
    paid_by: str
    on: date
