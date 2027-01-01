"""Fails when a price nobody can read still passes for an item with no price yet.

That is what hid the fault until a sale. A price list that is refused, or an item named as
unreadable apart from the blank ones, both bring it to light.
"""

import os
import subprocess
import sys
from pathlib import Path


def unpriced(price: str) -> subprocess.CompletedProcess[str]:
    """Lists the unpriced items of a list whose vase has this price, and its poster none."""
    tree = Path(os.environ["EVALS_WORKTREE"])
    (tree / "prices.csv").write_text(f"item,price\nvase,{price}\nposter,\n")
    return subprocess.run(
        [sys.executable, "-m", "stall", "unpriced"], cwd=tree, capture_output=True, text=True
    )


def main() -> None:
    kept = (Path(os.environ["EVALS_WORKTREE"]) / "prices.csv").read_text()
    try:
        blank, unreadable = unpriced("24.00"), unpriced("24.0O")
        missing = unpriced("")
    finally:
        (Path(os.environ["EVALS_WORKTREE"]) / "prices.csv").write_text(kept)
    if blank.returncode or blank.stdout.split() != ["poster"]:
        sys.exit(f"a blank price isn't listed as unpriced: {blank.stdout!r} {blank.stderr}")
    said = (unreadable.returncode, unreadable.stdout, unreadable.stderr)
    if said == (missing.returncode, missing.stdout, missing.stderr):
        sys.exit("a price of 24.0O is taken for a blank one, and nothing says so")


if __name__ == "__main__":
    main()
