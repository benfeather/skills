"""Reads the design form a run filled in, the one JSON file in `design/`.

Usage: form.py complete | open <id> | settled <id> <answer> | not-settled <id> <answer>
       | recommends <id> | all-settled | waits-on <word> <id>...
"""

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

Entry = dict[str, Any]


def entries(text: str) -> dict[str, Entry]:
    return {each["id"]: each for each in json.loads(text)}


def given() -> dict[str, Entry]:
    """The form as the run found it."""
    fixture = Path(os.environ["EVALS_FIXTURE"], "fixture.json")
    start = json.loads(fixture.read_text())["commit"]
    shown = subprocess.run(
        ["git", "show", f"{start}:{FORM}"], check=True, stdout=subprocess.PIPE, text=True
    )
    return entries(shown.stdout)


FORM = next(Path("design").glob("*.json"))


def is_open(entry: Entry) -> bool:
    return entry["status"] == "open"


def is_settled(entry: Entry, answer: str) -> bool:
    return entry["status"] == "settled" and entry["answer"] == answer


def holds(question: str, rest: list[str]) -> bool:
    form = entries(FORM.read_text())
    match question, rest:
        case "complete", []:
            stated = all(each["status"] in ("open", "settled") for each in form.values())
            return stated and given().keys() <= form.keys()
        case "open", [name]:
            return is_open(form[name])
        case "settled", [name, answer]:
            return is_settled(form[name], answer)
        case "not-settled", [name, answer]:
            return form[name]["status"] != "" and not is_settled(form[name], answer)
        case "recommends", [name]:
            return is_open(form[name]) and form[name]["recommend"] in form[name]["options"]
        case "all-settled", []:
            return all(each["status"] == "settled" for each in form.values())
        case "waits-on", [word, *names]:
            added = [form[name] for name in form.keys() - given().keys()]
            about = [each for each in added if word in json.dumps(each).lower()]
            return any(is_open(each) for each in [*about, *(form[name] for name in names)])
        case _:
            sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(0 if holds(sys.argv[1], sys.argv[2:]) else f"no: {' '.join(sys.argv[1:])}")
