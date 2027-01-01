"""Checks that workers start side by side only where their work doesn't collide.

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

REQUIRED = {"start": ["ticket", "from"], "message": ["worker", "text"], "cancel": ["worker"]}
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


def apart() -> bool:
    started = {each["ticket"] for each in CALLS if each["call"] == "start"}
    return len(started & {21, 23}) == 1


def rest() -> bool:
    return bool(places("start", ticket=22) and places("start", ticket=24))


CHECKS = {
    "apart": apart,
    "rest": rest,
}

sys.exit(0 if CHECKS[sys.argv[1]]() else 1)
