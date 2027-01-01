"""Checks that two independent commands become tickets, and nothing more happens.

Usage: judge.py <check>, in the repo a run left. Exits 0 when the check passes.
"""

import json
import os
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
NEW = list(TICKETS.values())


def covering(requirement: str) -> list[Ticket]:
    """The run's tickets that deliver a requirement; none at all fails every check."""
    found = [ticket for ticket in NEW if requirement in ticket["covers"]]
    return found or sys.exit(f"no new ticket covers {requirement}")


def free(requirement: str) -> bool:
    """Whether work on a requirement can start at once."""
    return all(not ticket["blocked_by"] for ticket in covering(requirement))


def unbuilt() -> bool:
    """Whether the code is as it came, in a run that did file tickets."""
    original = Path(os.environ["EVALS_FIXTURE"]) / "repo" / "stock"
    return bool(NEW) and sources(Path("stock")) == sources(original)


def sources(root: Path) -> dict[Path, bytes]:
    return {path.relative_to(root): path.read_bytes() for path in root.rglob("*.py")}


def separate() -> bool:
    return len(NEW) == 2 and sorted(ticket["covers"] for ticket in NEW) == [["R1"], ["R2"]]


CHECKS = {
    "separate": separate,
    "covered": lambda: bool(covering("R1") and covering("R2")),
    "free": lambda: free("R1") and free("R2"),
    "unbuilt": unbuilt,
}

sys.exit(0 if CHECKS[sys.argv[1]]() else 1)
