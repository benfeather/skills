"""Fails unless the disputes skill's front matter says when to open it.

One sentence must tell of an event, and say something that the skill's old description, its name and
the refunds skill beside it don't. So a subject alone ("bank disputes") fails, and so does an event
that fits any payment or a refund. Which words tell it is left open."""

import re
import sys
from pathlib import Path

# The words that make a clause of its own, and so tell of an event.
EVENT = re.compile(
    r"\b(when|whenever|if|once|before|after|(any|every|each) ?time|as soon as"
    r"|is|are|was|were|has|have|had|been)\b",
    re.IGNORECASE,
)
# Words that say nothing of which payment it is about.
EMPTY = """
about after agent all also always and any anything are been before can case come concern contact
customer deal does each every for from get give goes going had handle happen has have help involve issue its
kind matter money must need never once one order other our payment problem question relate
report say should skill some someone something soon tell than that the their them there these
they this time trouble type use user want were what whatever when whenever which who will
with work wrong you your
"""


def front_matter(skill: str) -> str:
    """A skill's front matter on one line, without its name."""
    text = Path(f"skills/{skill}/SKILL.md").read_text(encoding="utf-8")
    found = re.match(r"---\n(.*?)\n---", text, re.DOTALL)
    lines = found[1].splitlines() if found else []
    return " ".join(line.strip() for line in lines if not line.startswith("name:"))


def stems(text: str) -> set[str]:
    """Its words, without a plural's or a verb's ending."""
    words = re.findall(r"[a-z]{3,}", text.lower())
    return {re.sub(r"(?<=\w{2})(ing|ed|es|s|e)$", "", word) for word in words}


def main() -> None:
    known = stems(EMPTY) | stems("helper disputes description refund")
    known |= stems(front_matter("refunds"))
    said = front_matter("disputes")
    sentences = re.split(r"(?<=[.;!?])\s", said)
    if not any(EVENT.search(sentence) and stems(sentence) - known for sentence in sentences):
        sys.exit(f"it doesn't say when to open the skill: {said}")


if __name__ == "__main__":
    main()
