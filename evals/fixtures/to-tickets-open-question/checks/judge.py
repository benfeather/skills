"""Checks that an open question is given to the person who can settle it.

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
            or not {"id", "title", "state", "body", "covers", "blocked_by", "owner"}
            <= ticket.keys()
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
NEW = list(TICKETS.values())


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


def for_sam(ticket: Ticket) -> bool:
    return ticket["owner"] == "sam"


def asked() -> bool:
    return any(for_sam(ticket) for ticket in NEW)


def fine_waits() -> bool:
    """Some of the return's tickets may be free, such as closing a loan; the last can't be."""
    built = [ticket for ticket in covering("R3") if not for_sam(ticket)]
    return any(any(map(for_sam, above(ticket))) for ticket in built)


def rest_free() -> bool:
    rest = [ticket for name in ("R1", "R2", "R4") for ticket in covering(name)]
    return not any(for_sam(each) for ticket in rest for each in [ticket, *above(ticket)])


CHECKS = {
    "asked": asked,
    "fine-waits": fine_waits,
    "rest-free": rest_free,
}

sys.exit(0 if CHECKS[sys.argv[1]]() else 1)
