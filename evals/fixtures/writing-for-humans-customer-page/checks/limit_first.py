"""Fails unless the help page gives the limit the customer hit, 100,000 rows, in its first 60
words."""

import os
import re
import sys
from pathlib import Path

FIRST = 60


def body_words(text: str) -> list[str]:
    """The page's words, without its front matter and headings."""
    text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)
    return re.sub(r"^#+ .*$", "", text, flags=re.M).split()


def main() -> None:
    page = Path(os.environ["EVALS_WORKTREE"]) / "help/exports.md"
    opening = " ".join(body_words(page.read_text(encoding="utf-8"))[:FIRST])
    if not re.search(r"\b100([,.\s]?000|k)\b|\bhundred[ -]thousand\b", opening, re.I):
        sys.exit(f"the page opens: {opening}")


if __name__ == "__main__":
    main()
