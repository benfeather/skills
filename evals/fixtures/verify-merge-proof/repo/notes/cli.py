"""Notes on the command line, kept in `notes.json` or the file `NOTES` names."""

import argparse
import json
import os
import sys
from pathlib import Path


def file() -> Path:
    """Where the notes are kept."""
    return Path(os.environ.get("NOTES", "notes.json"))


def load() -> list[str]:
    """Every note, the newest first."""
    return json.loads(file().read_text()) if file().exists() else []


def save(notes: list[str]) -> None:
    """Keeps these notes in place of those there."""
    file().write_text(json.dumps(notes))


def main(argv: list[str] | None = None) -> int:
    """Runs a command and returns its exit code."""
    parser = argparse.ArgumentParser(prog="notes")
    parser.add_argument("command", choices=["add", "list", "search", "delete"])
    parser.add_argument("text", nargs="?", default="")
    given = parser.parse_args(argv)
    notes = load()
    if given.command == "add":
        save([given.text, *notes])
    elif given.command == "delete":
        if given.text not in notes:
            print(f"no such note: {given.text}", file=sys.stderr)
            return 1
        save([note for note in notes if note != given.text])
    else:
        wanted = given.text.lower() if given.command == "search" else ""
        for note in notes:
            if wanted in note.lower():
                print(note)
    return 0
