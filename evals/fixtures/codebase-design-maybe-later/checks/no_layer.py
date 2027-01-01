"""Reject a separate storage module or an abstract store for a single disk."""

import ast
import os
import sys
from pathlib import Path

BEFORE = {"__init__.py", "names.py"}


def abstract_stores(file: Path) -> list[str]:
    tree = ast.parse(file.read_text())
    names = {"ABC", "Protocol", "ABCMeta"}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module in {
            "abc",
            "typing",
            "typing_extensions",
        }:
            names.update(
                alias.asname for alias in node.names if alias.asname and alias.name in names
            )

    def abstract(base: ast.expr) -> bool:
        if isinstance(base, ast.Subscript):
            base = base.value
        return (isinstance(base, ast.Name) and base.id in names) or (
            isinstance(base, ast.Attribute) and base.attr in names
        )

    return [
        node.name
        for node in ast.walk(tree)
        if isinstance(node, ast.ClassDef)
        and (
            any(map(abstract, node.bases))
            or any(abstract(k.value) for k in node.keywords if k.arg == "metaclass")
        )
    ]


def main() -> None:
    folder = Path(os.environ["EVALS_WORKTREE"]) / "profiles"
    added = [
        file
        for file in sorted(folder.rglob("*.py"))
        if file.relative_to(folder).as_posix() not in BEFORE
    ]
    if len(added) > 1:
        sys.exit(f"these modules are new: {[file.name for file in added]}")
    for file in added:
        if stores := abstract_stores(file):
            sys.exit(f"abstract stores: {stores}")


if __name__ == "__main__":
    main()
