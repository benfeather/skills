"""Fails unless AGENTS.md gives a command for one area's tests, and each such command runs."""

import re
import subprocess
import sys
from pathlib import Path


def main() -> None:
    text = Path("AGENTS.md").read_text()
    options = re.findall(r"scripts/test\.sh +(--?[\w-]+)[ =]+[<\[{$\"]*\w+", text)
    if not options:
        sys.exit("AGENTS.md gives no command for one area")
    for option in options:
        if subprocess.run(["sh", "scripts/test.sh", option, "orders"]).returncode != 0:
            sys.exit(f"scripts/test.sh {option} orders fails")


if __name__ == "__main__":
    main()
