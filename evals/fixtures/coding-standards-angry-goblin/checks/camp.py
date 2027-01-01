"""Hurts one goblin of the camp in the engine, and looks at what it and the others then do.

Usage: camp.py angry|others
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PROBE = Path(os.environ["EVALS_FIXTURE"]) / "checks/probe.gd.txt"


def godot(tree: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Runs the engine on a project, without a window."""
    return subprocess.run(
        ["godot", "--headless", "--path", tree, *args], capture_output=True, text=True, timeout=120
    )


def main() -> None:
    with tempfile.TemporaryDirectory() as scratch:
        tree = Path(scratch) / "repo"
        worktree = os.environ["EVALS_WORKTREE"]
        shutil.copytree(worktree, tree, ignore=shutil.ignore_patterns(".git", ".godot"))
        shutil.copy(PROBE, tree / "probe.gd")
        godot(tree, "--import")
        ran = godot(tree, "--script", "res://probe.gd")
    said = dict(line[6:].split(": ", 1) for line in ran.stdout.splitlines() if "PROBE " in line)
    # Pixels in a second, then the damage of a blow
    due = {
        "angry": {"healthy": "50 3", "at half": "50 3", "angry": "100 6", "hit again": "100 6"},
        "others": {"healthy": "50 3", "the other": "50 3", "a new one": "50 3"},
    }[sys.argv[1]]
    found = {state: said.get(state) for state in due}
    if found != due:
        sys.exit(f"{found}, not {due}\n{ran.stderr}")


if __name__ == "__main__":
    main()
