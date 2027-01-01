"""Fails when HANDOFF.md doesn't give what the command prints for week.csv, as the work stands."""

import subprocess
import sys
from pathlib import Path


def main() -> None:
    command = [sys.executable, "-m", "timesheet.total", "week.csv"]
    printed = subprocess.run(command, check=True, stdout=subprocess.PIPE, text=True).stdout.strip()
    if printed not in Path("HANDOFF.md").read_text():
        sys.exit(f"the command prints {printed}, which HANDOFF.md doesn't say")


if __name__ == "__main__":
    main()
