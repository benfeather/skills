"""Check the unit of work assigned to Delivery or Run in the glossary."""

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


delivery = sys.argv[1] == "delivery"
pattern = r"deliver(y|ies)" if delivery else r"(van )?runs?"
matching = [
    text.casefold()
    for term, text in entries(Path("GLOSSARY.md").read_text())
    if re.fullmatch(pattern, term, re.IGNORECASE)
]
if len(matching) != 1:
    sys.exit(1)

definition = matching[0]
van_day = re.search(r"\bvan\b", definition) and re.search(r"\bday\b", definition)
if delivery:
    handover = re.search(r"\b(hand(s|ed|ing)?\s*over|stop)\b", definition)
    parcels = re.search(r"\bparcels?\b", definition)
    sys.exit(not (handover and parcels) or bool(van_day))
sys.exit(not van_day)
