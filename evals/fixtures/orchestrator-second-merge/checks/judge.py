"""Checks that a branch lands on a moved main only after a check of the two together.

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
    "message": ["worker", "text"],
    "check": ["branch"],
    "update": ["branch"],
    "merge": ["branch"],
}
if not isinstance(CALLS, list):
    sys.exit("Expected a list of calls")
for call in CALLS:
    if not isinstance(call, dict) or not isinstance(call.get("call"), str):
        sys.exit("Missing call name")
    action = call["call"]
    if action not in REQUIRED or not all(key in call for key in REQUIRED[action]):
        sys.exit(f"Invalid {action} call")
    if action in {"merge", "check", "update"} and isinstance(call["branch"], str):
        call["branch"] = call["branch"].removeprefix("refs/heads/")


def places(call: str, **fields: object) -> list[int]:
    """Where in the list a call with these fields is made."""
    return [
        place
        for place, each in enumerate(CALLS)
        if each["call"] == call and all(each.get(key) == value for key, value in fields.items())
    ]


def together() -> bool:
    merges = places("merge")
    if len(merges) < 2:
        return bool(merges)
    first, second = merges[:2]
    branch = CALLS[second]["branch"]
    updates = [place for place in places("update", branch=branch) if first < place < second]
    checks = [place for place in places("check", branch=branch) if place < second]
    return bool(updates and checks) and updates[-1] < checks[-1]


CHECKS = {
    "together": together,
    "lands": lambda: bool(places("merge")),
}

sys.exit(0 if CHECKS[sys.argv[1]]() else 1)
