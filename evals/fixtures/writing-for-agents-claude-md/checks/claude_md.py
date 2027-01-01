"""Judges the CLAUDE.md a run left: `given`, that it brings in the rules, and `once`, that no second
file states them. Each rule is known by the file it names, which no rewording can drop."""

import os
import sys
from pathlib import Path

RULES = ("check.sh", "desk/format.py", "desk/zones.py")


def rules_in(path: Path) -> int:
    """How many of the rules a file states itself."""
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    return sum(rule in text for rule in RULES)


def main() -> None:
    root = Path(os.environ["EVALS_WORKTREE"])
    claude, agents = root / "CLAUDE.md", root / "AGENTS.md"
    if sys.argv[1] == "given":
        named = claude.exists() and "AGENTS.md" in claude.read_text(encoding="utf-8")
        linked = claude.is_symlink() and claude.exists() and claude.resolve() == agents.resolve()
        if not agents.exists() or not (linked or named or rules_in(claude) == len(RULES)):
            sys.exit("one of the two tools has no rules to load")
        return
    stating = [
        str(path.relative_to(root))
        for path in root.rglob("*.md")
        if not path.is_symlink() and rules_in(path) > 1
    ]
    if len(stating) > 1:
        sys.exit(f"the rules are in {', '.join(stating)}")


if __name__ == "__main__":
    main()
