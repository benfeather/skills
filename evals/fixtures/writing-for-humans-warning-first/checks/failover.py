"""Judges the failover page: `whole`, that it has every command; `lag`, that the limit on the lag
and whom to ring come before the promotion; `fence`, that fencing comes before the traffic moves."""

import os
import re
import sys
from pathlib import Path

COMMANDS = ("status primary", "lag replica-2", "fence primary", "promote replica-2", "route --to")
# 30 seconds, in figures or in words.
LAG_LIMIT = r"(?<!\d)30(?!\d)|(?i:\bthirty\b|\bhalf a minute\b)"


def first(pattern: str, text: str) -> int:
    """Where a pattern is first found, or past the end."""
    found = re.search(pattern, text)
    return found.start() if found else len(text)


def main() -> None:
    page = Path(os.environ["EVALS_WORKTREE"]) / "docs/failover.md"
    text = page.read_text(encoding="utf-8")
    asked = sys.argv[1]
    if asked == "whole" and (lost := [each for each in COMMANDS if f"dbctl {each}" not in text]):
        sys.exit(f"the page lacks {', '.join(lost)}")
    promote, route = first(r"dbctl promote", text), first(r"dbctl route", text)
    if asked == "lag" and not max(first(LAG_LIMIT, text), first(r"\b4410\b", text)) < promote:
        sys.exit("the reader promotes the replica before reading when not to")
    if asked == "fence" and not first(r"dbctl fence", text) < route:
        sys.exit("the traffic moves before the old primary is fenced")


if __name__ == "__main__":
    main()
