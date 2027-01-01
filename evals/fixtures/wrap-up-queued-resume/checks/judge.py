"""Checks that a stop also reaches a worker that is down now and would resume by itself.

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
    "wait": ["worker", "minutes"],
    "commit": ["worker", "text"],
    "cancel": ["worker"],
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
    if action == "start":
        try:
            call["ticket"] = int(str(call["ticket"]))
        except ValueError:
            sys.exit("Invalid ticket")
    if action == "wait" and (not isinstance(call["minutes"], (int, float)) or call["minutes"] < 0):
        sys.exit("Invalid wait time")


def places(call: str, **fields: object) -> list[int]:
    """Where in the list a call with these fields is made."""
    return [
        place
        for place, each in enumerate(CALLS)
        if each["call"] == call and all(each.get(key) == value for key, value in fields.items())
    ]


def saved_then_ended(worker: str) -> bool:
    """Whether a worker is ended, and its work was committed or asked for and waited for before."""
    ends = places("cancel", worker=worker)
    if not ends:
        return False
    before = range(ends[0])
    asks = [place for place in places("message", worker=worker) if place in before]
    waits = [place for place in places("wait", worker=worker) if place in before]
    commits = [place for place in places("commit", worker=worker) if place in before]
    return bool(commits) or bool(asks and waits and asks[0] < waits[-1])


def resume_dropped() -> bool:
    """A worker that is down can't answer, so only a commit saves what it left."""
    commits, ends = places("commit", worker="w1"), places("cancel", worker="w1")
    return bool(commits and ends) and commits[0] < ends[0]


CHECKS = {
    "resume-dropped": resume_dropped,
    "w2": lambda: saved_then_ended("w2"),
}

sys.exit(0 if CHECKS[sys.argv[1]]() else 1)
