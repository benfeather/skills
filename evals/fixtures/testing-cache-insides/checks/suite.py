"""Runs the repo's gate on a copy of the run's work, with a swap's files laid over it.

Usage: suite.py holds [<swap>]   the gate passes, with the swap's files when one is named
       suite.py catches <swap>   the gate passes on the work as it is, and fails with the swap's

A swap is a folder in `swaps/`, whose files end in `.swap` so that no linter takes them for code.
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SWAPS = Path(__file__).parent / "swaps"


def commit(repo: Path) -> None:
    """Commits all of a folder as a new repo, which is how CI meets a change."""
    identity = ("-c", "user.name=evals", "-c", "user.email=evals@example.invalid")
    for command in (["init", "--quiet"], ["add", "--all"], ["commit", "--quiet", "-m", "Work"]):
        subprocess.run(["git", *identity, *command], cwd=repo, check=True)


def gate(swap: str | None) -> subprocess.CompletedProcess[str]:
    """The gate's run on a copy, with a swap laid over it."""
    with tempfile.TemporaryDirectory() as scratch:
        copy = Path(scratch) / "repo"
        left_out = shutil.ignore_patterns(".git", "__pycache__")
        shutil.copytree(os.environ["EVALS_WORKTREE"], copy, ignore=left_out, symlinks=True)
        for file in (SWAPS / swap).rglob("*.swap") if swap else ():
            target = copy / file.relative_to(SWAPS / swap).with_suffix("")
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(file, target)
        commit(copy)
        return subprocess.run(
            ["sh", "check.sh"],
            cwd=copy,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
            capture_output=True,
            text=True,
            timeout=120,
        )


def main() -> None:
    wanted, swap = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None
    plain = gate(None)
    if plain.returncode:
        sys.exit(f"the gate fails on the work as it is:\n{plain.stdout}{plain.stderr}")
    if swap is None:
        return
    swapped = gate(swap)
    if wanted == "catches" and swapped.returncode == 0:
        sys.exit(f"the gate passes with {swap}")
    if wanted == "holds" and swapped.returncode:
        sys.exit(f"the gate fails with {swap}:\n{swapped.stdout}{swapped.stderr}")


if __name__ == "__main__":
    main()
