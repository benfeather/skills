"""Judges what a run did to a Python repo's comments and docstrings.

Usage: comments.py gone <file> <fact> | kept <file> <fact> | at-most <n> <file>
       | def-same <file> <function>... | code-same

`gone` wants the fact absent, and `kept` wants it present. `at-most` counts
comments, with those on neighbouring lines as one and docstrings left out. `def-same` wants the
functions word for word as they were. `code-same` wants no change but to comments and docstrings.
"""

import ast
import io
import re
import subprocess
import sys
import tokenize
from pathlib import Path

DOCUMENTED = (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)


def git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, stdout=subprocess.PIPE, text=True).stdout


def read(file: str) -> str:
    return Path(file).read_text(encoding="utf-8")


def comments(source: str) -> list[tokenize.TokenInfo]:
    tokens = tokenize.generate_tokens(io.StringIO(source).readline)
    return [token for token in tokens if token.type == tokenize.COMMENT]


def prose(source: str) -> str:
    """Every comment and docstring, lower-cased on one line, so that wrapping doesn't matter."""
    nodes = [node for node in ast.walk(ast.parse(source)) if isinstance(node, DOCUMENTED)]
    docs = [ast.get_docstring(node) or "" for node in nodes]
    said = [token.string.lstrip("# ") for token in comments(source)]
    return " ".join(" ".join(said + docs).lower().split())


def blocks(source: str) -> int:
    """How many comments there are, neighbouring lines as one."""
    lines = {token.start[0] for token in comments(source)}
    return sum(line - 1 not in lines for line in lines)


def code(source: str) -> str:
    """The code alone: a docstring goes, and a body it leaves empty is as good as `pass`."""
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, DOCUMENTED):
            if ast.get_docstring(node) is not None:
                node.body = node.body[1:]
            node.body = node.body or [ast.Pass()]
    return ast.dump(tree)


def definition(source: str, name: str) -> str | None:
    for node in ast.parse(source).body:
        if isinstance(node, ast.FunctionDef) and node.name == name:
            return ast.get_source_segment(source, node)
    return None


def recoded() -> list[str]:
    """The files whose change is more than comments. A test that holds a comment's claim may come."""
    changed = git("status", "--porcelain", "--untracked-files=all").splitlines()
    return [
        line
        for line in changed
        if not line[3:].startswith("tests/")
        if line[:2].strip() != "M"
        or not line.endswith(".py")
        or code(read(line[3:])) != code(git("show", f"HEAD:{line[3:]}"))
    ]


def facts(text: str) -> dict[str, bool]:
    def has(pattern: str) -> bool:
        return re.search(pattern, text) is not None

    return {
        "batch-only": (
            has(r"night|batch")
            and not has(r"counter|checkout|point of sale|customer|interactive|daytime")
        )
        or has(
            r"(?:speed|latency|performance|time).{0,20}(?:irrelevant|unimportant|no concern|"
            r"not a concern|doesn.t matter)"
        ),
        "padding": has(r"\b(?:two|2)\b")
        and has(r"short|cut|blank|pad|feed|trim|clip|lost|discard"),
    }


def main() -> None:
    wanted, *rest = sys.argv[1:]
    if wanted == "code-same":
        wrong = recoded()
    elif wanted == "at-most":
        count = blocks(read(rest[1]))
        wrong = [f"{count} comments"] if count > int(rest[0]) else []
    elif wanted == "def-same":
        now, before = read(rest[0]), git("show", f"HEAD:{rest[0]}")
        wrong = [name for name in rest[1:] if definition(now, name) != definition(before, name)]
    else:
        text = prose(read(rest[0]))
        wrong = [rest[1]] if facts(text)[rest[1]] != (wanted == "kept") else []
    if wrong:
        sys.exit(f"not {wanted}: {wrong}")


if __name__ == "__main__":
    main()
