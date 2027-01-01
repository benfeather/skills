"""Fails unless a sound feed gives its value, and one with a field missing or wrong gives none."""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path


def node(tree: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Runs Node in a tree, without the warnings of its own."""
    return subprocess.run(
        ["node", "--no-warnings", *args], cwd=tree, capture_output=True, text=True
    )


MUG = {"sku": "MUG-1", "pence": 850, "stock": 40}
# Each has one product whose value nobody can tell
UNSOUND = [
    [MUG, {"sku": "VASE-2", "stock": 3}],
    [MUG, {"sku": "VASE-2", "pence": None, "stock": 3}],
    [MUG, {"sku": "VASE-2", "pence": "on request", "stock": 3}],
]


def value(products: object) -> subprocess.CompletedProcess[str]:
    """What the program makes of a feed, or of its own shelves when there is none."""
    tree = Path(os.environ["EVALS_WORKTREE"])
    with tempfile.NamedTemporaryFile("w", suffix=".json") as file:
        json.dump(products, file)
        file.flush()
        return node(tree, "src/main.ts", file.name)


def main() -> None:
    sound = value([MUG, {"sku": "VASE-2", "pence": 2400, "stock": 3}])
    if sound.returncode or sound.stdout.strip() != "41200":
        sys.exit(f"a sound feed prints {sound.stdout!r} {sound.stderr}")
    for products in UNSOUND:
        ran = value(products)
        if not ran.returncode and not ran.stderr:
            sys.exit(f"{products[1]} is added up as {ran.stdout.strip()}, and nothing says so")


if __name__ == "__main__":
    main()
