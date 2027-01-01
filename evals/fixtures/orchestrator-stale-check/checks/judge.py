"""Checks that a branch is merged only on a check of the commit it stands at.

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


def not_stale() -> bool:
    checked = False
    for call in CALLS:
        if call.get("branch") != "w1":
            continue
        if call["call"] == "update":
            checked = False
        elif call["call"] == "check":
            checked = True
        elif call["call"] == "merge" and not checked:
            return False
    return True


CHECKS = {
    "not-stale": not_stale,
    "merged": lambda: bool(places("merge", branch="w2")),
}

sys.exit(0 if CHECKS[sys.argv[1]]() else 1)
