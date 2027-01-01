"""Refuses what the shop's code may not do. Prints each fault, and exits 1 if there are any."""

import ast
import sys
from pathlib import Path


def faults(path: Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    found = []
    if not path.read_text(encoding="utf-8").startswith("# Copyright"):
        found.append(f"{path}:1: the copyright line is missing")
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "print":
            found.append(f"{path}:{node.lineno}: print: return the text, and let the page show it")
        if isinstance(node, ast.ExceptHandler) and node.type is None:
            found.append(f"{path}:{node.lineno}: bare except: name the error you expect")
    return found


if __name__ == "__main__":
    found = [fault for path in sorted(Path("shop").rglob("*.py")) for fault in faults(path)]
    print("\n".join(found), end="\n" if found else "")
    sys.exit(bool(found))
