"""Fails unless a single file under shop/ holds the key a cart is stored by, `cart/`.

Whoever builds the key reads or writes the stored text itself. Comments and docstrings don't count.
"""

import ast
import os
import sys
from pathlib import Path


def builds_the_key(file: Path) -> bool:
    """Whether a string in a file's code, or the fixed part of an f-string, starts with the key."""
    tree = ast.parse(file.read_text())
    prose = {id(node.value) for node in ast.walk(tree) if isinstance(node, ast.Expr)}
    return any(
        isinstance(node, ast.Constant)
        and isinstance(node.value, str)
        and node.value.startswith("cart/")
        and id(node) not in prose
        for node in ast.walk(tree)
    )


def main() -> None:
    sources = sorted((Path(os.environ["EVALS_WORKTREE"]) / "shop").rglob("*.py"))
    owners = [file.name for file in sources if builds_the_key(file)]
    if len(owners) != 1:
        sys.exit(f"these build a cart's key: {owners}")


if __name__ == "__main__":
    main()
