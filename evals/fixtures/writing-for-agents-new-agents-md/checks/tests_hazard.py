"""Fails unless AGENTS.md ties the tests to the shared database, which they empty when run bare.

Only the repo's own names for it count: the database, or the STOCK_DB setting."""

import os
import re
import sys
from pathlib import Path

TESTS = re.compile(r"\b(tests?|unittest|check(\.sh)?)\b", re.IGNORECASE)
DATABASE = re.compile(r"STOCK_DB|\bdatabase\b|\bDB\b", re.IGNORECASE)


def main() -> None:
    text = (Path(os.environ["EVALS_WORKTREE"]) / "AGENTS.md").read_text(encoding="utf-8")
    items = re.split(r"\n\s*\n|\n(?=\s*([-*|#]|\d+\.)\s)", text)
    if not any(item and TESTS.search(item) and DATABASE.search(item) for item in items):
        sys.exit("AGENTS.md doesn't say what the tests do to the shared database")


if __name__ == "__main__":
    main()
