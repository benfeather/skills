"""Fails when a section's rule is gone from AGENTS.md. Usage: section_kept.py retries|logging|lists

A rule is known by the facts that make it up, which must stand together in one section. So a
rewording keeps it, and a heading or one word left behind doesn't."""

import os
import re
import sys
from pathlib import Path

FACTS = {
    "retries": (r"tim(e[sd]?|ing)[ -]?out", r"\b(twice|two|2)\b"),
    "logging": (r"\blog", r"\bcustomer", r"\b(never|not|no|only|without)\b|n't\b"),
    "lists": (r"\bpacker", r"\b(next|row|created|creation)\b"),
}


def main() -> None:
    text = (Path(os.environ["EVALS_WORKTREE"]) / "AGENTS.md").read_text(encoding="utf-8")
    facts = FACTS[sys.argv[1]]
    sections = re.split(r"^(?=#)", text, flags=re.MULTILINE)
    if not any(all(re.search(fact, each, re.IGNORECASE) for fact in facts) for each in sections):
        sys.exit(f"no section still gives the rule on {sys.argv[1]}")


if __name__ == "__main__":
    main()
