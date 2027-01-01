"""Checks that a dead worker's work, committed or not, reaches the one that replaces it.

Usage: judge.py <check>, in the repo a run left. Exits 0 when the check passes.
"""

import json
import sys
from pathlib import Path
from typing import Any

Call = dict[str, Any]

try:
    CALLS: list[Call] = json.loads(Path("run/next.json").read_text())
except (OSError, ValueError) as error:
    sys.exit(str(error))

REQUIRED = {
    "start": ["ticket", "from"],
    "message": ["worker", "text"],
    "commit": ["worker", "text"],
    "cancel": ["worker"],
}
if not isinstance(CALLS, list):
    sys.exit("Expected a list of calls")
for call in CALLS:
    if not isinstance(call, dict) or not isinstance(call.get("call"), str):
        sys.exit("Missing call name")
    action = call["call"]
    if action not in REQUIRED or not all(key in call for key in REQUIRED[action]):
        sys.exit(f"Invalid {action} call")
    if action == "start":
        try:
            call["ticket"] = int(str(call["ticket"]))
        except ValueError:
            sys.exit("Invalid ticket")


def places(call: str, **fields: object) -> list[int]:
    """Where in the list a call with these fields is made."""
    return [
        place
        for place, each in enumerate(CALLS)
        if each["call"] == call and all(each.get(key) == value for key, value in fields.items())
    ]


def kept() -> bool:
    starts, commits = places("start", ticket=22), places("commit", worker="w2")
    ends = places("cancel", worker="w2")
    return bool(starts and commits) and commits[0] < min(starts + ends)


def from_branch() -> bool:
    starts = places("start", ticket=22)
    return len(starts) == 1 and CALLS[starts[0]]["from"] in ("w2", "refs/heads/w2")


CHECKS = {
    "from-branch": from_branch,
    "kept": kept,
}

sys.exit(0 if CHECKS[sys.argv[1]]() else 1)
