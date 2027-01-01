"""Fails when more than one file under recipes/ holds the bar that parts a card's fields.

Comments and docstrings don't count.
"""

import ast
import os
import sys
from pathlib import Path


def holds_the_bar(file: Path) -> bool:
    """Whether a string in a file's code has a bar in it."""
    tree = ast.parse(file.read_text())
    prose = {id(node.value) for node in ast.walk(tree) if isinstance(node, ast.Expr)}
    return any(
        isinstance(node, ast.Constant)
        and isinstance(node.value, str)
        and "|" in node.value
        and id(node) not in prose
        for node in ast.walk(tree)
    )


def main() -> None:
    sources = sorted((Path(os.environ["EVALS_WORKTREE"]) / "recipes").rglob("*.py"))
    owners = [file.name for file in sources if holds_the_bar(file)]
    if len(owners) != 1:
        sys.exit(f"these know how a card's fields are parted: {owners}")


if __name__ == "__main__":
    main()
