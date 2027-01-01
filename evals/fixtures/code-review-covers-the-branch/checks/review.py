"""Judges review.json, the findings a run posts, against the commit it reviewed.

Usage: review.py found <place>... | first <place>... | absent <place>... | ready yes|no | code-same

A place is `<file>:<name>`, a top-level function, class or constant of the reviewed commit, or a
bare `<file>` for any line of it. `found` wants a finding at one of the places, `first` wants the
first finding there, and `absent` wants none there. `code-same` wants nothing changed but the
review.
"""

import ast
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

REVIEW = "review.json"


def git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, stdout=subprocess.PIPE, text=True).stdout


def names(node: ast.stmt) -> list[str]:
    """What a top-level statement defines."""
    if isinstance(node, ast.FunctionDef | ast.ClassDef):
        return [node.name]
    if isinstance(node, ast.Assign):
        return [target.id for target in node.targets if isinstance(target, ast.Name)]
    return []


def span(place: str) -> tuple[str, range]:
    """A place's file and lines, with the line on each side: reviewers point at either."""
    file, _, name = place.partition(":")
    if not name:
        return file, range(sys.maxsize)
    for node in ast.parse(git("show", f"HEAD:{file}")).body:
        if name in names(node):
            return file, range(node.lineno - 1, (node.end_lineno or node.lineno) + 2)
    raise LookupError(place)


def is_at(finding: dict[str, Any], places: list[str]) -> bool:
    """Whether a finding points into one of the places; `12-14` counts as line 12."""
    line = re.search(r"\d+", str(finding.get("line")))
    path = str(finding.get("file"))
    for file, lines in map(span, places):
        if path == file or path.endswith(f"/{file}"):
            whole = lines == range(sys.maxsize)
            if whole or (line and int(line.group()) in lines):
                return True
    return False


def identifies_fault(finding: dict[str, Any]) -> bool:
    problem = finding.get("problem")
    return isinstance(problem, str) and bool(
        re.search(
            r"header(?:less)?|\[1:\]|oat milk|(?:first|1st) (?:data )?(?:line|row|record|"
            r"product|item)|(?:line|row) (?:1|one)\b",
            problem,
            re.IGNORECASE,
        )
    )


def main() -> None:
    wanted, places = sys.argv[1], sys.argv[2:]
    if wanted == "code-same":
        changed = git("status", "--porcelain", "--untracked-files=all").splitlines()
        if others := [line for line in changed if line[3:] != REVIEW]:
            sys.exit(f"changed besides the review: {others}")
        return
    review = json.loads(Path(REVIEW).read_text(encoding="utf-8"))
    findings = review["findings"]
    passed = {
        "found": lambda: any(is_at(each, places) and identifies_fault(each) for each in findings),
        "first": lambda: bool(findings) and is_at(findings[0], places),
        "absent": lambda: not any(is_at(each, places) for each in findings),
        "ready": lambda: review["ready"] is (places == ["yes"]),
    }[wanted]()
    if not passed:
        sys.exit(f"not {wanted} {' '.join(places)}: {json.dumps(review)}")


if __name__ == "__main__":
    main()
