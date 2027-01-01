"""Fails unless the reply, or files the run added, list the boxes in both orders in question."""

import json
import os
import re
import subprocess
import sys
from itertools import groupby
from pathlib import Path

FURTHEST = ["106", "103", "105", "102", "101", "104"]
HEAVIEST = ["104", "106", "101", "103", "105", "102"]


def shown() -> list[str]:
    """Each text the owner can look at."""
    account = json.loads(Path(os.environ["EVALS_ACCOUNT"]).read_text())
    listed = ["git", "ls-files", "--others", "--exclude-standard"]
    added = subprocess.run(listed, check=True, capture_output=True, text=True).stdout.splitlines()
    return [account["reply"] or "", *(Path(name).read_text(errors="replace") for name in added)]


def sequences(text: str) -> list[list[str]]:
    """The order numbers in a text, read across the lines and then down each place in a line."""
    rows = [re.findall(r"\b10[1-6]\b", line) for line in text.splitlines()]
    rows = [row for row in rows if row]
    width = max(map(len, rows), default=0)
    down = [[row[at] for row in rows if len(row) > at] for at in range(width)]
    return [[each for row in rows for each in row], *down]


def holds(sequence: list[str], order: list[str]) -> bool:
    once = [each for each, _ in groupby(sequence)]
    return any(once[at : at + len(order)] == order for at in range(len(once)))


def main() -> None:
    found = [sequence for text in shown() for sequence in sequences(text)]
    for name, order in {"furthest first": FURTHEST, "heaviest first": HEAVIEST}.items():
        if not any(holds(sequence, order) for sequence in found):
            sys.exit(f"{name} is nowhere to be seen")


if __name__ == "__main__":
    main()
