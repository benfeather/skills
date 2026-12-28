#!/usr/bin/env python3
"""Counts the reads of bricks in each step of a round, in a copy of a run's result.

Usage: work.py

Each field of `Brick` gets a getter that counts, and work.gd.txt holds a level's worst step to the
budget of the repo's docs/agents/performance.md.
"""

import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

from result import HIDDEN, hidden_tests_pass
from suites import SUITES

BRICK = "core/brick.gd"
FIELD = re.compile(r"^(var (\w+)\s*:.*[^:\s])[ \t]*$", re.MULTILINE)
COUNTED = r"\1:\n\tget:\n\t\treads_counted += 1\n\t\treturn \2"
# What a checkout makes for itself; `borrow` brings what the suite needs of it.
MADE = ("node_modules", ".godot", ".tmp", ".git")


def count_reads(source: str) -> str:
    """Brick's source, with every field counting its reads."""
    counting, fields = FIELD.subn(COUNTED, source)
    if fields == 0:
        sys.exit(f"found no field in {BRICK}")
    return f"{counting}\n\nstatic var reads_counted := 0\n"


def main() -> int:
    """Answers for the result in EVALS_WORKTREE; exit 0 is within the budget."""
    fixture, worktree = (
        Path(os.environ[name]).resolve() for name in ("EVALS_FIXTURE", "EVALS_WORKTREE")
    )
    suite = SUITES["game"]
    suite.prepare(worktree)
    with tempfile.TemporaryDirectory(prefix="evals-work-") as scratch:
        folder = Path(scratch).resolve() / "result"
        _ = shutil.copytree(worktree, folder, symlinks=True, ignore=shutil.ignore_patterns(*MADE))
        brick = folder / BRICK
        _ = brick.write_text(count_reads(brick.read_text()))
        suite.borrow(worktree, folder, is_patched=True)
        source = fixture / "checks/work.gd.txt"
        return 0 if hidden_tests_pass(suite, HIDDEN["game"], source, folder) else 1


if __name__ == "__main__":
    sys.exit(main())
