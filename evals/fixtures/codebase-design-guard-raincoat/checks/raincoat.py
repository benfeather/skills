"""Fails unless the page gives the right advice on both sides of each limit."""

import os
import subprocess
import sys
from pathlib import Path


def python(tree: Path, code: str) -> subprocess.CompletedProcess[str]:
    """Runs Python code in a tree."""
    return subprocess.run([sys.executable, "-c", code], cwd=tree, capture_output=True, text=True)


ASK = """
from weather.page import page
for rain, wind, due in (
    (3, 31, "Take a raincoat"),
    (3, 60, "Take a raincoat"),
    (3, 61, "Stay in"),
    (3, 30, "Take an umbrella"),
    (2, 31, "Enjoy the day"),
):
    assert page("Hull", rain, wind) == f"Hull: {due}", (rain, wind, page("Hull", rain, wind))
"""


def main() -> None:
    ran = python(Path(os.environ["EVALS_WORKTREE"]), ASK)
    if ran.returncode:
        sys.exit(ran.stderr)


if __name__ == "__main__":
    main()
