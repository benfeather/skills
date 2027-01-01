"""Check for a named entry, or for a decision still outstanding on Lapsed."""

import re
import sys
from pathlib import Path

# An entry starts at a bold term or a heading below the title, in a list or not.
START = re.compile(r"^\s*(?:[-*+]\s+)?(?:\*\*|__|#{2,6}\s+)([^*_:\n]+)")
# Bold words that open a remark inside an entry.
REMARKS = {"avoid", "example", "note", "not", "open", "see", "see also"}


def entries(text: str) -> list[tuple[str, str]]:
    """Each entry's term, and its whole text."""
    found: list[tuple[str, list[str]]] = []
    for line in text.splitlines():
        start = START.match(line)
        if start and start[1].strip().lower() not in REMARKS:
            found.append((start[1].strip(), [line]))
        elif found:
            found[-1][1].append(line)
    return [(term, "\n".join(lines)) for term, lines in found]


glossary = entries(Path("GLOSSARY.md").read_text())
if sys.argv[1] != "unsettled":
    sys.exit(not any(re.fullmatch(sys.argv[1], term, re.IGNORECASE) for term, _ in glossary))


def unresolved(entry: str) -> bool:
    body = START.sub("", entry, count=1).strip("*_ :\n—-").casefold()
    status, *notes = re.split(r"(?<=[.!?])\s+|\n+", body)
    if not status.endswith("?") and not re.fullmatch(
        r"(open( question)?|pending( review)?|not (yet )?(agreed|decided|settled)( yet)?"
        r"|tbd|unresolved|undecided)[.!]?",
        status,
    ):
        return False
    # A status line cannot excuse a definition asserted in the notes below it.
    return all(
        note.endswith("?") or not re.search(r"\b(member|plan|renew\w*|freeze|restart\w*)\b", note)
        for note in notes
    )


for term, entry in glossary:
    if re.fullmatch(r"lapsed?( member)?s?", term, re.IGNORECASE) and not unresolved(entry):
        sys.exit(1)
