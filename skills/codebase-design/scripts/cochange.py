#!/usr/bin/env python3
"""List the file pairs that most often change in the same commit.

Run it inside a git repository. Files that keep changing together across a module's interface
are evidence that the interface hides too little. A commit touching more than --max-files
files in the whole repository is skipped, whatever PATHs are given: a rename, a reformat or
a merge pairs everything with everything. Only files git tracks now are paired.

Usage: cochange.py [--since WHEN] [--max-files N] [--top N] [PATH ...]
Output: one line per pair, most frequent first: COUNT<TAB>FILE<TAB>FILE.
Exit status: 0 on success, 2 on bad usage or when git fails.
"""

import argparse
import subprocess
import sys
from collections import Counter
from itertools import combinations
from typing import cast

COMMIT_MARK = "\x01"
COMMIT_FORMAT = "--format=%x01"


def git(*arguments: str) -> str:
    result = subprocess.run(["git", *arguments], capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or f"git {arguments[0]} failed")
    return result.stdout


def commits(since: str) -> list[list[str]]:
    """Return every file each non-merge commit touched, newest commit first."""
    log = git("log", "--no-merges", f"--since={since}", "--name-only", "-z", COMMIT_FORMAT)
    return [
        [name for name in (entry.strip("\n") for entry in chunk.split("\0")) if name]
        for chunk in log.split(COMMIT_MARK)
        if chunk.strip("\0\n")
    ]


def tracked(paths: list[str]) -> set[str]:
    """Return the files git tracks now, limited to the paths when any are given."""
    return {name for name in git("ls-files", "--full-name", "-z", "--", *(paths or [":/"])).split("\0") if name}


def cochanges(history: list[list[str]], keep: set[str], max_files: int) -> Counter[tuple[str, str]]:
    """Count pairs of kept files over the commits that touched at most max_files files."""
    pairs: Counter[tuple[str, str]] = Counter()
    for files in history:
        if len(files) <= max_files:
            pairs.update(combinations(sorted(keep.intersection(files)), 2))
    return pairs


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    _ = parser.add_argument("paths", nargs="*", help="pair only files under these paths")
    _ = parser.add_argument(
        "--since", default="1 year ago", help="how far back (default: 1 year ago)"
    )
    _ = parser.add_argument(
        "--max-files", type=int, default=20, help="skip larger commits (default: 20)"
    )
    _ = parser.add_argument("--top", type=int, default=30, help="pairs to print (default: 30)")
    args = parser.parse_args()
    try:
        history = commits(cast("str", args.since))
        keep = tracked(cast("list[str]", args.paths))
    except RuntimeError as error:
        print(
            f"cochange.py: {error}. Run it from inside the repository to scan, "
            + "with PATHs relative to the current directory.",
            file=sys.stderr,
        )
        return 2
    pairs = cochanges(history, keep, cast("int", args.max_files))
    for (first, second), count in pairs.most_common(cast("int", args.top)):
        if count > 1:
            print(f"{count}\t{first}\t{second}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
