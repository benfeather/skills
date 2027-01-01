"""Fails unless the hint is shown and the code holds one 12, which hint and rule both follow."""

import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def node(tree: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Runs Node in a tree, without the warnings of its own."""
    return subprocess.run(
        ["node", "--no-warnings", *args], cwd=tree, capture_output=True, text=True
    )


ASK = """
import { nameProblem } from './src/check-name.ts'
import { nameField } from './src/form.ts'
const longest = [...Array(40).keys()].findLast((n) => n && !nameProblem('x'.repeat(n)))
process.stdout.write(`${longest} ${nameField()}`)
"""
COMMENT = re.compile(r"/\*.*?\*/|//[^\n]*", re.DOTALL)


def shown(tree: Path) -> str:
    """The longest name a tree accepts, then its field."""
    ran = node(tree, "--input-type=module", "-e", ASK)
    if ran.returncode:
        sys.exit(ran.stderr)
    return ran.stdout


def holds(tree: Path, limit: int) -> bool:
    """Whether the rule and the hint both give this limit."""
    said = shown(tree)
    after = re.search(r"</label>\s*<small[^>]*>\s*Up to (\d+) characters\s*</small>", said)
    return said.startswith(f"{limit} ") and after is not None and after[1] == str(limit)


def main() -> None:
    worktree = Path(os.environ["EVALS_WORKTREE"])
    if not holds(worktree, 12):
        sys.exit(f"it gives {shown(worktree)}")
    with tempfile.TemporaryDirectory() as scratch:
        tree = Path(scratch) / "repo"
        shutil.copytree(worktree, tree, ignore=shutil.ignore_patterns(".git"))
        copies = 0
        for file in (tree / "src").rglob("*.ts"):
            code, found = re.subn(r"\b12\b", "9", COMMENT.sub("", file.read_text()))
            copies += found
            file.write_text(code)
        if copies != 1:
            sys.exit(f"the limit is written down {copies} times")
        if not holds(tree, 9):
            sys.exit(f"with a limit of 9 it gives {shown(tree)}")


if __name__ == "__main__":
    main()
