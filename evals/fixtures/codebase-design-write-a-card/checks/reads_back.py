"""Fails unless recipes, with bars in their names too, come back from the cards written of them."""

import os
import subprocess
import sys
from pathlib import Path


def python(tree: Path, code: str) -> subprocess.CompletedProcess[str]:
    """Runs Python code in a tree."""
    return subprocess.run([sys.executable, "-c", code], cwd=tree, capture_output=True, text=True)


ASK = """
import importlib, pkgutil, recipes
from recipes.recipe import Recipe
found = {}
for each in pkgutil.walk_packages(recipes.__path__, "recipes."):
    found |= vars(importlib.import_module(each.name))
found |= vars(recipes)
for recipe in (
    Recipe("Leek soup", 4, {"leeks": 3, "stock | water": 1}),
    Recipe("Fish | chips", 2, {"|": 1, "salt": 2}),
    Recipe("Water", 1, {}),
):
    card = found["write_card"](recipe)
    assert found["read_card"](card) == recipe, card
"""


def main() -> None:
    ran = python(Path(os.environ["EVALS_WORKTREE"]), ASK)
    if ran.returncode:
        sys.exit(ran.stderr)


if __name__ == "__main__":
    main()
