"""Runs the rules that lint.json switches on over every module in app/."""

import ast
import json
import sys
from collections.abc import Callable
from pathlib import Path


def wildcard_import(node: ast.AST) -> str | None:
    if isinstance(node, ast.ImportFrom) and node.names[0].name == "*":
        return f"name what you import from {node.module}"
    return None


def bare_except(node: ast.AST) -> str | None:
    if isinstance(node, ast.ExceptHandler) and node.type is None:
        return "name the exception you expect"
    return None


RULES: dict[str, Callable[[ast.AST], str | None]] = {
    "no-bare-except": bare_except,
    "no-wildcard-import": wildcard_import,
}


def main() -> None:
    switched_on = [name for name, on in json.loads(Path("lint.json").read_text()).items() if on]
    found = [
        f"{path}:{getattr(node, 'lineno', 1)}: {name}: {fault}"
        for path in sorted(Path("app").rglob("*.py"))
        for node in ast.walk(ast.parse(path.read_text()))
        for name in switched_on
        if (fault := RULES[name](node))
    ]
    sys.exit("\n".join(found) or None)


if __name__ == "__main__":
    main()
