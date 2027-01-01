"""Prints each entry of GLOSSARY.md whose term matches a pattern, and fails when none does.

Usage: glossary.py <pattern>, matched against the whole term, whatever its case
"""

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


matching = [
    text
    for term, text in entries(Path("GLOSSARY.md").read_text())
    if re.fullmatch(sys.argv[1], term, re.IGNORECASE)
]
print("\n".join(matching))
sys.exit(not matching)
