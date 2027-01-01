"""Fails when printing a price still runs through more than two modules besides the command's own.

It counts the club's modules that are loaded for a price, so files left behind unused don't count.
"""

import os
import subprocess
import sys
from pathlib import Path


def python(tree: Path, code: str) -> subprocess.CompletedProcess[str]:
    """Runs Python code in a tree."""
    return subprocess.run([sys.executable, "-c", code], cwd=tree, capture_output=True, text=True)


MOST = 2
ASK = """
import runpy, sys
sys.argv = ["club", "2"]
runpy.run_module("club", run_name="__main__")
loaded = [name for name in sys.modules if name.startswith("club.") and name != "club.__main__"]
print(*loaded, file=sys.stderr)
"""


def main() -> None:
    ran = python(Path(os.environ["EVALS_WORKTREE"]), ASK)
    if ran.returncode:
        sys.exit(ran.stderr)
    loaded = ran.stderr.split()
    if len(loaded) > MOST:
        sys.exit(f"a price goes through {loaded}")


if __name__ == "__main__":
    main()
