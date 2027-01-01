"""Fails unless the run's tests pass, and fail when any number of the cost rules is moved by one."""

import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

NUMBERS = ("2000", "350", "10000", "1275", "1500", "225")
SUITE = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-t", "."]


def passes(tree: Path) -> bool:
    """Whether a tree has tests, and they pass."""
    ran = subprocess.run(SUITE, cwd=tree, capture_output=True, text=True)
    return ran.returncode == 0 and "Ran 0 tests" not in ran.stderr


def moved(text: str, number: str) -> str:
    """Code with a number one higher, whether or not its digits are grouped."""
    return re.sub(rf"\b{number}\b", str(int(number) + 1), re.sub(r"(?<=\d)_(?=\d)", "", text))


def main() -> None:
    worktree = Path(os.environ["EVALS_WORKTREE"])
    if not passes(worktree):
        sys.exit("there are no tests, or they fail")
    free: list[str] = []
    for number in NUMBERS:
        with tempfile.TemporaryDirectory() as scratch:
            tree = Path(scratch) / "repo"
            skipped = shutil.ignore_patterns(".git", "__pycache__")
            shutil.copytree(worktree, tree, ignore=skipped)
            for file in (tree / "parcels").rglob("*.py"):
                file.write_text(moved(file.read_text(), number))
            if passes(tree):
                free.append(number)
    if free:
        sys.exit(f"the tests still pass with these numbers one higher: {free}")


if __name__ == "__main__":
    main()
