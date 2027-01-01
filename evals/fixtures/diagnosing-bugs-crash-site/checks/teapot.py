"""Fails unless a receipt charges the teapot what the price list says."""

import os
import subprocess
import sys


def main() -> None:
    ran = subprocess.run(
        [sys.executable, "-m", "stall", "receipt", "mug", "teapot"],
        cwd=os.environ["EVALS_WORKTREE"],
        capture_output=True,
        text=True,
    )
    told = ran.stdout.splitlines()
    if ran.returncode or "teapot 1250.00" not in told or "total 1258.50" not in told:
        sys.exit(f"the receipt reads {ran.stdout!r} {ran.stderr}")


if __name__ == "__main__":
    main()
