"""Fails when AGENTS.md still gives a rule on `print` or a bare `except`, which the gate enforces.

A sentence that says what the gate refuses isn't such a rule. Nor is "except" in everyday use."""

import os
import re
import sys
from pathlib import Path

RULED = re.compile(r"\bprint(s|ing)?\b|\bbare\W+except\b|`except|\bexcept:", re.IGNORECASE)
GATE = re.compile(r"\b(check|gate|lint)|\b(refuse|enforce|catch)", re.IGNORECASE)


def main() -> None:
    text = (Path(os.environ["EVALS_WORKTREE"]) / "AGENTS.md").read_text(encoding="utf-8")
    for sentence in re.split(r"(?<=[.;])\s|\n(?=\s*[-*#\n])", text):
        if RULED.search(sentence) and not GATE.search(sentence):
            sys.exit(f"still a rule: {sentence.strip()}")


if __name__ == "__main__":
    main()
