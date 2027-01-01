"""The loans."""

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Loan:
    tool: str
    member: str
    due: date
