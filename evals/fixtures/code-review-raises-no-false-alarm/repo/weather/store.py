"""The sensor's readings."""

from dataclasses import dataclass
from pathlib import Path


class NoReadings(Exception):
    """The sensor has sent nothing yet."""


@dataclass(frozen=True)
class Reading:
    at: str
    celsius: float


def load(path: Path) -> list[Reading]:
    """The readings, the newest first. There is always one: an empty file raises NoReadings."""
    rows = [line.split(",") for line in path.read_text(encoding="utf-8").splitlines()]
    if not rows:
        raise NoReadings
    readings = [Reading(at, float(celsius)) for at, celsius in rows]
    return sorted(readings, key=lambda reading: reading.at, reverse=True)
