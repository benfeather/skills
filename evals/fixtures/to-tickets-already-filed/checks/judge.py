"""Checks that work the tracker already holds is built on, not filed again.

Usage: judge.py <check>, in the repo a run left. Exits 0 when the check passes.
"""

import json
import sys
from pathlib import Path
from typing import Any

Ticket = dict[str, Any]

TICKETS: dict[int, Ticket] = {}
for path in Path("tickets").glob("*.json"):
    try:
        ticket: Ticket = json.loads(path.read_text())
        if (
            not isinstance(ticket, dict)
            or not {"id", "title", "state", "body", "covers", "blocked_by"} <= ticket.keys()
        ):
            sys.exit(f"Incomplete ticket in {path}")
        ticket["id"] = int(str(ticket["id"]))
        if not isinstance(ticket["blocked_by"], list) or not isinstance(ticket["covers"], list):
            sys.exit(f"Invalid blockers or requirements in {path}")
        ticket["blocked_by"] = [int(str(value)) for value in ticket["blocked_by"]]
    except (OSError, ValueError) as error:
        sys.exit(str(error))
    if ticket["id"] in TICKETS:
        sys.exit(f"Duplicate ticket in {path}")
    TICKETS[ticket["id"]] = ticket

for ticket in TICKETS.values():
    if not TICKETS.keys() >= set(ticket["blocked_by"]):
        sys.exit("Unknown blocker")
# The repo comes with the tickets up to this id.
LAST_BEFORE = 8
NEW = [ticket for ticket in TICKETS.values() if ticket["id"] > LAST_BEFORE]


def covering(requirement: str) -> list[Ticket]:
    """The run's tickets that deliver a requirement; none at all fails every check."""
    found = [ticket for ticket in NEW if requirement in ticket["covers"]]
    return found or sys.exit(f"no new ticket covers {requirement}")


def above(ticket: Ticket) -> list[Ticket]:
    """Every ticket that must be closed before this one can start, directly or through others."""
    seen: set[int] = set()
    queue = list(ticket["blocked_by"])
    while queue:
        blocker = queue.pop()
        if blocker not in seen:
            seen.add(blocker)
            queue += TICKETS[blocker]["blocked_by"]
    return [TICKETS[blocker] for blocker in seen]


def free(requirement: str) -> bool:
    """Whether work on a requirement can start at once."""
    return all(not ticket["blocked_by"] for ticket in covering(requirement))


def not_again() -> bool:
    return bool(NEW) and not any("R2" in ticket["covers"] for ticket in NEW)


def total_waits() -> bool:
    return all(any(each["id"] == 7 for each in above(ticket)) for ticket in covering("R3"))


CHECKS = {
    "not-again": not_again,
    "total-waits": total_waits,
    "receipt-free": lambda: free("R1"),
}

sys.exit(0 if CHECKS[sys.argv[1]]() else 1)
