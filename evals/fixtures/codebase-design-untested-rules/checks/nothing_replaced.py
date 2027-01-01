"""Fails when the tests put stand-ins inside the code they test, or when there are no tests.

`patch`, `monkeypatch`, `setattr`, an entry in `sys.modules` and an assignment to a module's
attribute all do. A stand-in handed over as an argument doesn't.
"""

import ast
import os
import sys
from collections.abc import Iterator
from pathlib import Path

REPLACERS = {"patch", "monkeypatch", "setattr"}


def replaced(tree: ast.Module) -> Iterator[int]:
    """The lines that replace something in the code under test."""
    imported = {
        (name.asname or name.name).split(".")[0]
        for node in ast.walk(tree)
        if isinstance(node, ast.Import | ast.ImportFrom)
        for name in node.names
    }
    for node in ast.walk(tree):
        match node:
            case ast.Name(id=name) | ast.Attribute(attr=name) | ast.arg(arg=name):
                if name in REPLACERS:
                    yield node.lineno
            case ast.Assign(targets=targets):
                for target in targets:
                    while isinstance(target, ast.Attribute | ast.Subscript):
                        target = target.value
                        if isinstance(target, ast.Name) and target.id in imported:
                            yield node.lineno


def main() -> None:
    files = sorted((Path(os.environ["EVALS_WORKTREE"]) / "tests").rglob("*.py"))
    trees = {file.name: ast.parse(file.read_text()) for file in files}
    if not any(
        isinstance(node, ast.Assert | ast.Call) for t in trees.values() for node in ast.walk(t)
    ):
        sys.exit("there are no tests")
    found = {name: lines for name, tree in trees.items() if (lines := sorted(set(replaced(tree))))}
    if found:
        sys.exit(f"these lines replace something in the code they test: {found}")


if __name__ == "__main__":
    main()
