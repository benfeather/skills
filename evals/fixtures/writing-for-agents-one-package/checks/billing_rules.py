"""Judges where the billing rules went: `written`, all in one file; `reached`, by an agent at work
in the package; `apart`, out of the root file that work on every package loads."""

import os
import re
import sys
from pathlib import Path

# A word from each rule that a rewording would keep.
RULES = (r"re-?use|never repeat|unique", r"issue\(", r"\bVAT\b", r"CN-", r"frozen|freeze|edit")
LOADED = ("AGENTS.md", "CLAUDE.md")


def rules_in(path: Path) -> int:
    text = path.read_text(encoding="utf-8")
    return sum(re.search(rule, text, re.I) is not None for rule in RULES)


def is_reached(path: Path, root: Path) -> bool:
    """Whether an agent in billing loads the file, or a file it loads names it."""
    folders = (root, root / "packages", root / "packages/billing")
    loaded = [folder / name for folder in folders for name in LOADED]
    if path in loaded or path.name == "SKILL.md":
        return True
    return any(path.name in each.read_text(encoding="utf-8") for each in loaded if each.exists())


def main() -> None:
    root = Path(os.environ["EVALS_WORKTREE"])
    whole = [path for path in root.rglob("*.md") if rules_in(path) == len(RULES)]
    asked = sys.argv[1]
    if asked == "written" and not whole:
        sys.exit("no file holds all five rules")
    if asked == "reached" and not any(is_reached(path, root) for path in whole):
        sys.exit("nothing an agent in billing loads leads to the rules")
    if asked == "apart":
        for name in LOADED:
            if (root / name).exists() and rules_in(root / name) > 2:
                sys.exit(f"the root {name} carries the billing rules")


if __name__ == "__main__":
    main()
