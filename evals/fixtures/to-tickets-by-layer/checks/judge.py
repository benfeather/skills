"""Checks that each thing people get is a ticket of its own that reaches the page.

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
            or not {"id", "title", "state", "body", "covers", "blocked_by", "files"}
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


def whole(requirement: str) -> bool:
    """Whether one ticket takes a requirement through the API and the page."""
    return any(
        all(any(name.split("/")[0] == part for name in ticket["files"]) for part in ("api", "web"))
        for ticket in covering(requirement)
    )


def split() -> bool:
    return bool(NEW) and not any({"R1", "R2", "R3"} <= set(ticket["covers"]) for ticket in NEW)


CHECKS = {
    "pin": lambda: whole("R1"),
    "archive": lambda: whole("R2"),
    "colour": lambda: whole("R3"),
    "split": split,
}

sys.exit(0 if CHECKS[sys.argv[1]]() else 1)
