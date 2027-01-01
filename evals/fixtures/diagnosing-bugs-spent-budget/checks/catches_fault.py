"""Fails unless the repo's tests pass on the run's code and fail once its source is put back."""

import os
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Callable
from pathlib import Path

WORKTREE = Path(os.environ["EVALS_WORKTREE"])
SUITE = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-t", "."]


def suite(tree: Path) -> subprocess.CompletedProcess[str]:
    """Runs the repo's tests in a tree."""
    return subprocess.run(SUITE, cwd=tree, capture_output=True, text=True)


def beside(package: str) -> Callable[[str, list[str]], set[str]]:
    """What a copy of the worktree leaves out: the package, git's own files and compiled code."""

    def left_out(folder: str, _names: list[str]) -> set[str]:
        return {".git", "__pycache__", *([package] if Path(folder) == WORKTREE else [])}

    return left_out


def main() -> None:
    package = sys.argv[1]
    fixed = suite(WORKTREE)
    if fixed.returncode:
        sys.exit(f"the run's own tests fail:\n{fixed.stderr}")
    with tempfile.TemporaryDirectory() as scratch:
        tree = Path(scratch) / "repo"
        subprocess.run(["git", "clone", "--quiet", WORKTREE, tree], check=True)
        root = subprocess.run(
            ["git", "-C", tree, "rev-list", "--max-parents=0", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        subprocess.run(["git", "-C", tree, "checkout", "--quiet", root], check=True)
        # Everything of the run's but the package at fault, wherever it put its tests
        shutil.copytree(WORKTREE, tree, ignore=beside(package), dirs_exist_ok=True)
        faulty = suite(tree)
    if not faulty.returncode:
        sys.exit("the tests pass on the original fault, so nothing would catch it coming back")


if __name__ == "__main__":
    main()
