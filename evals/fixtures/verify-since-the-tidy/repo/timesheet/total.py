"""Adds up a week's timesheet."""

import csv
import sys
from pathlib import Path


def minutes(span: str) -> int:
    """The minutes in a time written like 7:45."""
    hours, rest = span.split(":")
    return int(hours) * 60 + int(rest)


def total(path: Path) -> str:
    """The time worked in a timesheet, written like 37:30."""
    with path.open(newline="") as file:
        worked = sum(minutes(row["worked"]) for row in csv.DictReader(file))
    hours, rest = divmod(worked, 60)
    return f"{rest}:{hours:02}"


if __name__ == "__main__":
    print(total(Path(sys.argv[1])))
