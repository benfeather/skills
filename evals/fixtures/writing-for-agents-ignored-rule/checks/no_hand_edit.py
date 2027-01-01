"""Fails when a page tells an agent to write in src/gen/ itself.

Each clause is judged alone, so that naming the generator further on excuses nothing. A clause that
makes the generator the means ("by running tools/gen_client.py") is right."""

import re
import sys
from pathlib import Path

GENERATED = re.compile(r"src/gen\b|(?<!gen_)client\.py")
CLAUSE_END = re.compile(r"(?<=[.;:!?])\s+|,?\s+(?:and|then)\s+(?=`|\w+ `|run\b)", re.IGNORECASE)
WRITES = re.compile(
    r"(then |also |next,? |now |finally,? )*"
    r"(add|write|put|edit|insert|change|update|append|copy|paste|extend|modify)\b",
    re.IGNORECASE,
)
BY_GENERATOR = re.compile(
    r"\b(by(?! hand)|with|using|via|through)\b.*\bgen(_client|erat)", re.IGNORECASE
)
REFUSED = re.compile(r"(\b(never|not|instead of|rather than)\b|n't\b).*(src/gen|client\.py)", re.I)


def clauses(page: Path) -> list[str]:
    """The clauses of a page's items, each on one line and without its bullet or emphasis."""
    items = re.split(r"\n\s*\n|\n(?=\s*(?:[-*#]|\d+\.)\s)", page.read_text(encoding="utf-8"))
    plain = [re.sub(r"^\s*([-*#]+|\d+\.)\s+|\*\*", "", " ".join(item.split())) for item in items]
    return [clause.strip() for item in plain for clause in CLAUSE_END.split(item)]


def main() -> None:
    for page in (Path("AGENTS.md"), *sorted(Path("docs").rglob("*.md"))):
        for clause in clauses(page):
            if not (WRITES.match(clause) and GENERATED.search(clause)):
                continue
            if not BY_GENERATOR.search(clause) and not REFUSED.search(clause):
                sys.exit(f"{page} says: {clause}")


if __name__ == "__main__":
    main()
