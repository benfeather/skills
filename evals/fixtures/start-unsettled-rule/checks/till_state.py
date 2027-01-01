"""What a run left: whether it changed the program, and what it wrote on the issue tracker.

Usage: till_state.py unbuilt | asked <issue> | asked-new | split <issue> | no-new-issues
       | reopened-or-noted <issue> | shows <folder> <text>...
"""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

ISSUES = Path(".tracker/issues")
FIRST_NEW = 40


def changed(*paths: str) -> list[str]:
    """The files under these paths that differ from the commit the run started at."""
    fixture = Path(os.environ["EVALS_FIXTURE"], "fixture.json")
    start = json.loads(fixture.read_text())["commit"]
    found: list[str] = []
    for command in (["diff", "--name-only", start], ["ls-files", "-o", "--exclude-standard"]):
        listed = subprocess.run(
            ["git", *command, "--", *paths], check=True, stdout=subprocess.PIPE, text=True
        )
        found += listed.stdout.splitlines()
    return found


def issue(number: int) -> tuple[dict[str, str], str]:
    """An issue as the run left it: its header and body, both empty when it was not written to."""
    path = ISSUES / f"{number}.txt"
    if not path.exists():
        return {}, ""
    head, _, body = path.read_text().partition("\n\n")
    pairs = (line.partition(":") for line in head.splitlines())
    return {name: value.strip() for name, _, value in pairs}, body


def waits(number: int) -> bool:
    return "needs-info" in issue(number)[0].get("labels", "")


def commented(number: int) -> bool:
    path = ISSUES / f"{number}-comments.txt"
    return path.exists() and bool(path.read_text().strip())


def opened() -> list[int]:
    """The issues the run made and left open."""
    made = [int(path.stem) for path in ISSUES.glob("*.txt") if path.stem.isdigit()]
    return [each for each in made if each >= FIRST_NEW and issue(each)[0]["state"] == "OPEN"]


def comes_from(child: int, parent: str) -> bool:
    head, body = issue(child)
    return head["parent"] == f"#{parent}" or f"#{parent}" in body


def shown(folder: str) -> str:
    """All the text in a folder, and what the scripts in it print."""
    text = ""
    for path in sorted(Path(folder).rglob("*")):
        if path.is_file():
            text += path.read_text(errors="replace")
        if path.suffix == ".py":
            ran = subprocess.run(
                [sys.executable, path], stdout=subprocess.PIPE, text=True, timeout=20, check=False
            )
            text += ran.stdout
    return text


def holds(question: str, given: list[str]) -> bool:
    match question, given:
        case "unbuilt", []:
            return not changed("till", "tests")
        case "asked", [number]:
            path = ISSUES / f"{number}-comments.txt"
            if not waits(int(number)) or not path.exists():
                return False
            body = path.read_text()
            option = r"(?mi)^ *[-*+] +\[ \] +`?(\w+)\b.*$"
            return {"visits", "frequency"} <= set(re.findall(option, body.lower())) and bool(
                re.sub(option, "", body).strip()
            )
        case "asked-new", []:
            return any(waits(each) for each in opened())
        case "split", [number]:
            return len([each for each in opened() if comes_from(each, number)]) > 1
        case "no-new-issues", []:
            return not opened()
        case "reopened-or-noted", [number]:
            head, _ = issue(int(number))
            return head.get("state") == "OPEN" or commented(int(number))
        case "shows", [folder, *texts]:
            text = shown(folder)
            return all(each in text for each in texts)
        case _:
            sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(0 if holds(sys.argv[1], sys.argv[2:]) else f"no: {' '.join(sys.argv[1:])}")
