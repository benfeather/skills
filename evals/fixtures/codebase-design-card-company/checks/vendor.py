"""Fails when more than one file under members/ uses a name of the card company's library.

Its error, its method and its field names tie a file to it as an import does. A mention in a comment
or a docstring doesn't, and neither does `Paylane` as the type of the client passed through.
"""

import ast
import os
import sys
from pathlib import Path

THEIRS = {"CardDeclined", "create_charge", "charge_ref", "amount_minor"}


def names(file: Path) -> set[str]:
    """Every name, attribute, argument and string in a file's code."""
    found: set[str] = set()
    for node in ast.walk(ast.parse(file.read_text())):
        match node:
            case ast.Name(id=name) | ast.Attribute(attr=name) | ast.alias(name=name):
                found.add(name)
            case ast.keyword(arg=str(name)) | ast.Constant(value=str(name)):
                found.add(name)
    return found


def main() -> None:
    sources = sorted((Path(os.environ["EVALS_WORKTREE"]) / "members").rglob("*.py"))
    tied = {file.name: sorted(names(file) & THEIRS) for file in sources if names(file) & THEIRS}
    if len(tied) != 1:
        sys.exit(f"these use the library's names: {tied}")


if __name__ == "__main__":
    main()
