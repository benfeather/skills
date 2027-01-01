#!/usr/bin/env python3
"""Prints the fixtures whose self-tests the gate must run, as paths from evals/, one a line.

A fixture's self-test runs when a file in its folder, or one that every self-test rests on, differs
from the merge-base with origin/master, whether committed or not. EVALS_SELF_TESTS=all asks for
every fixture and `none` for none, as CI's gate does, whose self-tests are jobs of their own.
"""

import os
import subprocess
import sys
from collections.abc import Iterable
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = "origin/master"
FIXTURES = "evals/fixtures/"
# The testbed's fixtures link its folder, the lockfile pins skill-evals, the harness that runs the
# fixtures, the flake pins the programs they run, and .github/ holds how CI runs them.
SHARED = ("evals/scripts/", "evals/testbed/", "bun.lock", "flake.", ".github/")
SCOPE = "EVALS_SELF_TESTS"


def git(repo: Path, *args: str) -> str:
    """A git command's output in a repo; a failure raises with git's reason shown."""
    return subprocess.run(
        ["git", "-C", repo, *args], check=True, stdout=subprocess.PIPE, text=True
    ).stdout


def changed_files(repo: Path) -> set[str]:
    """Every file that differs from the merge-base with BASE, by its path from the repo's root.

    Uncommitted, untracked and deleted files count, and so does a renamed file's old path.
    """
    fork = git(repo, "merge-base", "HEAD", BASE).strip()
    differing = git(repo, "diff", "--name-only", "--no-renames", "--no-relative", "-z", fork)
    untracked = git(repo, "ls-files", "--others", "--exclude-standard", "-z")
    return {path for path in (differing + untracked).split("\0") if path}


def fixtures_in(repo: Path) -> list[str]:
    """The fixtures, by name: the folders that hold a file git doesn't ignore.

    One that a merge retired can leave its `__pycache__` behind, which makes it no fixture.
    """
    held = git(repo, "ls-files", "--cached", "--others", "--exclude-standard", "-z", FIXTURES)
    there = [path for path in held.split("\0") if path and (repo / path).exists()]
    return sorted({path.removeprefix(FIXTURES).split("/")[0] for path in there})


def to_test(fixtures: Iterable[str], changed: Iterable[str]) -> list[str]:
    """The fixtures, by name, that these changed files can break."""
    paths = tuple(changed)
    if any(path.startswith(SHARED) for path in paths):
        return sorted(fixtures)
    return sorted(
        name for name in fixtures if any(path.startswith(f"{FIXTURES}{name}/") for path in paths)
    )


def main() -> int:
    """Prints the fixtures to test, says how many it left out, and returns the exit code."""
    scope = os.environ.get(SCOPE, "")
    if scope not in ("", "all", "none"):
        print(
            f"{SCOPE} is {scope!r}: set it to 'all' or 'none', or leave it unset", file=sys.stderr
        )
        return 2
    fixtures = fixtures_in(ROOT)
    chosen = {"all": fixtures, "none": []}.get(scope)
    try:
        chosen = to_test(fixtures, changed_files(ROOT)) if chosen is None else chosen
    except subprocess.CalledProcessError:
        print(f"can't compare with {BASE}: run `git fetch origin master`", file=sys.stderr)
        return 1
    if left_out := len(fixtures) - len(chosen):
        print(f"{left_out} unchanged fixtures not self-tested ({SCOPE}=all does)", file=sys.stderr)
    for name in chosen:
        print(f"fixtures/{name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
