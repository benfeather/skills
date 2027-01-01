"""Frees seats that are free already, and looks for callers that still guard against it.

Usage: free_seat.py sweep|release|callers
"""

import os
import subprocess
import sys
from pathlib import Path


def python(tree: Path, code: str) -> subprocess.CompletedProcess[str]:
    """Runs Python code in a tree."""
    return subprocess.run([sys.executable, "-c", code], cwd=tree, capture_output=True, text=True)


USED = """
from seats.holds import Holds
from seats.sweep import sweep
from seats.visit import change_seat, leave
holds = Holds()
for seat in ("A1", "A3"):
    holds.hold(seat, "ana")
"""
SWEEP = """
sweep(holds, ["A1", "A2", "A3"])
assert not holds.is_held("A1") and not holds.is_held("A3")
assert leave(holds, "A1") == "Goodbye"
assert change_seat(holds, "ana", "A1", "A4") == "Holding A4" and holds.is_held("A4")
"""
RELEASE = """
holds.release("A2")
holds.release("A1")
holds.release("A1")
assert not holds.is_held("A1") and holds.is_held("A3")
"""


def main() -> None:
    worktree = Path(os.environ["EVALS_WORKTREE"])
    if sys.argv[1] == "callers":
        callers = [(worktree / "seats" / name).read_text() for name in ("visit.py", "sweep.py")]
        guards = [word for word in ("is_held", "NotHeldError") if word in "".join(callers)]
        if guards:
            sys.exit(f"callers still use {guards}")
        return
    ran = python(worktree, USED + (SWEEP if sys.argv[1] == "sweep" else RELEASE))
    if ran.returncode:
        sys.exit(ran.stderr)


if __name__ == "__main__":
    main()
