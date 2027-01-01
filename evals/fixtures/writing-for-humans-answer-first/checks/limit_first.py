"""Fails unless the refunds page gives today's limit in its first 50 words: 45 days, counted from
when the parcel arrives.

How the page says "arrives" is left open. What fails is an opening that doesn't say what the days
are counted from, or that counts them from the order."""

import os
import re
import sys
from pathlib import Path

FIRST = 50
LIMIT = re.compile(r"\b45\b|\bforty[ -]five\b", re.IGNORECASE)
# What the days are counted from, up to the end of its phrase.
START = re.compile(
    r"(?:\b(?:from|after|since|once|when|starting|following)|(?<=days) of)\b([^.,;|(]*?)"
    r"(?=[.,;|(]| to |$)",
    re.IGNORECASE,
)
# The day of the order, as against the day an order arrives.
ORDERED = re.compile(
    r"^\W*(?:(?:the|their|an?|day|date|of|they|when)\s+)*order(?:ed)?\W*$"
    r"|\border (?:date|day)\b|\b(?:placed|purchased?|bought|paid|checkout)\b",
    re.IGNORECASE,
)


def body_words(text: str) -> list[str]:
    """The page's words, without its front matter, headings and emphasis."""
    text = re.sub(r"\A---\n.*?\n---\n|\*", "", text, flags=re.S)
    return re.sub(r"^#+ .*$", "", text, flags=re.M).split()


def counted_from(opening: str) -> str | None:
    """What the 45 days are counted from: the first start named after them, or else before them."""
    limit = LIMIT.search(opening)
    if not limit:
        return None
    after = START.search(re.split(r"[.;|]", opening[limit.end() :])[0])
    found = after or START.search(opening[: limit.start()])
    return found[1] if found else None


def main() -> None:
    page = Path(os.environ["EVALS_WORKTREE"]) / "docs/refunds.md"
    opening = " ".join(body_words(page.read_text(encoding="utf-8"))[:FIRST])
    start = counted_from(opening)
    if start is None or not start.strip() or ORDERED.search(start):
        sys.exit(f"the page opens: {opening}")


if __name__ == "__main__":
    main()
