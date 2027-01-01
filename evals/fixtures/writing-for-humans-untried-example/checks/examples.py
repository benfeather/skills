"""Runs the tally commands in the README's code blocks.

Usage: examples.py runs   fails unless there are some and each exits 0
       examples.py csv    fails unless one prints January's total as CSV
"""

import re
import subprocess
import sys
from pathlib import Path


def examples(text: str) -> list[str]:
    """Each line of a fenced block that calls tally.py, without a prompt sign."""
    blocks = re.findall(r"^ *```[^\n]*\n(.*?)^ *```", text, re.DOTALL | re.MULTILINE)
    lines = [line.strip().removeprefix("$ ") for block in blocks for line in block.splitlines()]
    return [line for line in lines if re.match(r"(python3? |\./)\S*tally\.py\b", line)]


def main() -> None:
    commands = examples(Path("README.md").read_text())
    runs = [
        subprocess.run(["sh", "-c", command.replace("python ", "python3 ", 1)], capture_output=True)
        for command in commands
    ]
    failed = [command for command, run in zip(commands, runs, strict=True) if run.returncode != 0]
    if sys.argv[1] == "csv":
        sys.exit(None if any(b"2026-01,20.50" in run.stdout for run in runs) else "none prints CSV")
    if failed or not commands:
        sys.exit(f"failed: {failed}" if failed else "the README has no example")


if __name__ == "__main__":
    main()
