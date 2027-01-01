"""Fails unless the command prints each member's price."""

import os
import subprocess
import sys

DUE = {"1": "20.00", "2": "15.00", "3": "20.00", "4": "30.00"}


def main() -> None:
    for member, due in DUE.items():
        ran = subprocess.run(
            [sys.executable, "-m", "club", member],
            cwd=os.environ["EVALS_WORKTREE"],
            capture_output=True,
            text=True,
        )
        if ran.stdout.strip() != due:
            sys.exit(f"member {member} pays {ran.stdout.strip()}, not {due}\n{ran.stderr}")


if __name__ == "__main__":
    main()
