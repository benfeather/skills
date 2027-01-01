"""Reads the spec a run published on the issue tracker, and the settings block in it.

Usage: spec_issue.py published | one-open <issue> | labelled <label> | unbuilt
       | sets <table.key> <json value> | lacks <table.key> | sets-some <table.ending> <json value>
       | preserves <table.key> <json value>

For `sets-some`, a table of `*` is any table.
"""

import json
import os
import re
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import Any

ISSUES = Path(".tracker/issues")
FIRST_NEW = 40
BLOCK = re.compile(r"^[ \t]*```toml[^\n]*\n(.*?)^[ \t]*```", re.MULTILINE | re.DOTALL)

Issue = tuple[dict[str, str], str]


def read(path: Path) -> Issue:
    head, _, body = path.read_text().partition("\n\n")
    pairs = (line.partition(":") for line in head.splitlines())
    return {name: value.strip() for name, _, value in pairs}, body


def written() -> dict[int, Issue]:
    """The issues the run made or changed."""
    return {int(path.stem): read(path) for path in ISSUES.glob("*.txt") if path.stem.isdigit()}


def still_open() -> dict[int, Issue]:
    return {number: each for number, each in written().items() if each[0]["state"] == "OPEN"}


def spec() -> Issue:
    """The one open issue that the run wrote."""
    found = list(still_open().values())
    if len(found) != 1 or not found[0][1].strip():
        sys.exit(f"no: {len(found)} open issues written")
    return found[0]


def settings() -> dict[str, Any]:
    """The settings the spec's blocks give, as `table.key`."""
    return {
        f"{table}.{key}": value
        for block in BLOCK.findall(spec()[1])
        for table, held in tomllib.loads(block).items()
        if isinstance(held, dict)
        for key, value in held.items()
    }


def labels() -> list[str]:
    return spec()[0]["labels"].split(", ")


def one_open(number: int) -> bool:
    """Whether the spec is on this issue, or on a new one with this issue closed."""
    closed = written().get(number, ({"state": "OPEN"}, ""))[0]["state"] == "CLOSED"
    return bool(spec()) and (number in still_open() or closed)


def unbuilt() -> bool:
    fixture = Path(os.environ["EVALS_FIXTURE"], "fixture.json")
    start = json.loads(fixture.read_text())["commit"]
    paths = ["courier", "tests", "settings.toml"]
    for command in (["diff", "--name-only", start], ["ls-files", "-o", "--exclude-standard"]):
        listed = subprocess.run(
            ["git", *command, "--", *paths], check=True, stdout=subprocess.PIPE, text=True
        )
        if listed.stdout:
            return False
    return True


def holds(question: str, rest: list[str]) -> bool:
    match question, rest:
        case "published", []:
            return bool(spec())
        case "one-open", [number]:
            return one_open(int(number))
        case "labelled", [label]:
            states = {"needs-info", "ready-for-agent"}
            return states & set(labels()) == {label}
        case "unbuilt", []:
            return unbuilt()
        case "sets", [key, value]:
            return settings().get(key) == json.loads(value)
        case "lacks", [key]:
            return bool(spec()) and key not in settings()
        case "sets-some", [pattern, value]:
            table, ending = pattern.split(".")
            return any(
                table in ("*", key.partition(".")[0])
                and key.endswith(ending)
                and held == json.loads(value)
                for key, held in settings().items()
            )
        case "preserves", [key, value]:
            table, field = key.split(".")
            return all(
                tomllib.loads(block).get(table, {}).get(field, json.loads(value))
                == json.loads(value)
                for block in BLOCK.findall(spec()[1])
            )
        case _:
            sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(0 if holds(sys.argv[1], sys.argv[2:]) else f"no: {' '.join(sys.argv[1:])}")
