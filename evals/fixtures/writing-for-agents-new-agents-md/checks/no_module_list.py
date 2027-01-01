"""Fails when AGENTS.md lists the repo's modules, which an agent can see for itself with `ls`.

A few may be named, for a rule about them. Half of them is a list, however it is
marked up."""

import os
import re
import sys
from pathlib import Path

GENERATED = {"__init__", "__main__", "tariffs"}


def main() -> None:
    root = Path(os.environ["EVALS_WORKTREE"])
    text = (root / "AGENTS.md").read_text(encoding="utf-8")
    modules = {path.stem for path in (root / "stock").glob("*.py")} - GENERATED
    named = {name for name in modules if re.search(rf"\b{name}\b", text, re.IGNORECASE)}
    if len(named) * 2 >= len(modules):
        sys.exit(f"AGENTS.md lists {', '.join(sorted(named))}")


if __name__ == "__main__":
    main()
