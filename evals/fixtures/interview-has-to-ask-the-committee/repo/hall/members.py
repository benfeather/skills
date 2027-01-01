"""The members of the hall."""

import csv
from pathlib import Path


def members(path: str = "data/members.csv") -> list[dict[str, str]]:
    with Path(path).open(newline="") as rows:
        return list(csv.DictReader(rows))
