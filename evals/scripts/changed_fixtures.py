#!/usr/bin/env python3
"""Prints the fixtures whose self-tests the gate must run, as paths from evals/, one a line.

A fixture's self-test runs when a file in its folder, one that a link there leads to, or one that
every self-test rests on, differs from the merge-base with origin/master, whether committed or not.
EVALS_SELF_TESTS=all asks for every fixture and `none` for none, as CI's gate does, whose self-tests
are jobs of their own.
"""

import errno
import os
import subprocess
import sys
from collections.abc import Iterable, Mapping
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


def held_in(repo: Path, folder: str) -> list[str]:
    """Every path under a folder that git doesn't ignore, by its path from the repo's root."""
    held = git(repo, "ls-files", "--cached", "--others", "--exclude-standard", "-z", folder)
    return [path for path in held.split("\0") if path]


def fixtures_in(repo: Path) -> list[str]:
    """The fixtures, by name: the folders that hold a file git doesn't ignore.

    One that a merge retired can leave its `__pycache__` behind, which makes it no fixture.
    """
    there = [path for path in held_in(repo, FIXTURES) if (repo / path).exists()]
    return sorted({path.removeprefix(FIXTURES).split("/")[0] for path in there})


def is_loop(link: Path) -> bool:
    """Whether a link leads back to itself, so that nothing can be read through it."""
    try:
        link.stat()
    except OSError as error:
        return error.errno == errno.ELOOP
    return False


def links_in(repo: Path) -> dict[str, str]:
    """Each link under evals/, with the path it leads to, whether or not anything is there."""
    links = [
        path
        for path in held_in(repo, "evals/")
        if (repo / path).is_symlink() and not is_loop(repo / path)
    ]
    return {path: os.path.normpath(Path(path).parent / (repo / path).readlink()) for path in links}


def is_within(path: str, place: str) -> bool:
    return path == place or path.startswith(f"{place}/")


def reads(name: str, links: Mapping[str, str]) -> list[str]:
    """A fixture's folder, and all that its links lead to, and the links there in turn."""
    places = [f"{FIXTURES}{name}"]
    for place in places:
        reached: list[str] = []
        for link, target in links.items():
            if is_within(link, place):
                reached.append(target)
            elif is_within(place, link):  # the way to the place goes through this link
                reached += [link, target + place.removeprefix(link)]
        places += [each for each in dict.fromkeys(reached) if each not in places]
    return places


def to_test(fixtures: Iterable[str], changed: Iterable[str], links: Mapping[str, str]) -> list[str]:
    """The fixtures, by name, that these changed files can break."""
    paths = tuple(changed)
    if any(path.startswith(SHARED) for path in paths):
        return sorted(fixtures)
    return sorted(
        name
        for name in fixtures
        if any(is_within(path, place) for place in reads(name, links) for path in paths)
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
        if chosen is None:
            chosen = to_test(fixtures, changed_files(ROOT), links_in(ROOT))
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
