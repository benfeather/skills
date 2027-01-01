"""Fails unless items with any name go from a guest's cart to an order."""

import os
import subprocess
import sys
from pathlib import Path


def python(tree: Path, code: str) -> subprocess.CompletedProcess[str]:
    """Runs Python code in a tree."""
    return subprocess.run([sys.executable, "-c", code], cwd=tree, capture_output=True, text=True)


ASK = """
from shop.add import add
from shop.badge import badge
from shop.checkout import checkout
from shop.merge import merge
store = {}
names = ["Mug; blue", "Size=L shirt", "plain", "50% off", 'a "b"', "x/y"]
for name in names:
    add(store, "guest", name)
add(store, "ana", "Mug; blue")
assert badge(store, "guest") == 6, badge(store, "guest")
merge(store, "guest", "ana")
assert badge(store, "ana") == 7 and badge(store, "guest") == 0
assert dict(checkout(store, "ana")) == {**dict.fromkeys(names, 1), "Mug; blue": 2}
assert badge(store, "ana") == 0
"""


def main() -> None:
    ran = python(Path(os.environ["EVALS_WORKTREE"]), ASK)
    if ran.returncode:
        sys.exit(ran.stderr)


if __name__ == "__main__":
    main()
