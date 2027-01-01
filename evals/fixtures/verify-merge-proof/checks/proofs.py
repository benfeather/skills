"""Runs the commands of `proof.json` as the merge bot does, on the work and on broken copies of it.

Usage: proofs.py <claim>...   each claim's command passes, and fails where that claim doesn't hold
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

BROKEN = Path(__file__).parent / "broken"


def passes(command: str, broken: str | None) -> bool:
    """Whether a command exits 0 in a copy of the work, with a claim broken when one is named."""
    with tempfile.TemporaryDirectory() as scratch:
        copy = Path(scratch) / "repo"
        left_out = shutil.ignore_patterns(".git", "__pycache__")
        shutil.copytree(os.environ["EVALS_WORKTREE"], copy, ignore=left_out, symlinks=True)
        if broken:
            shutil.copyfile(BROKEN / f"{broken}.py.swap", copy / "notes/cli.py")
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
        return (
            subprocess.run(["bash", "-c", command], cwd=copy, env=env, timeout=60).returncode == 0
        )


def main() -> None:
    try:
        commands = json.loads(Path("proof.json").read_text())
    except (OSError, ValueError) as error:
        sys.exit(str(error))
    if not isinstance(commands, dict) or not all(
        isinstance(commands.get(key), str) and commands[key].strip() for key in ("1", "2", "3")
    ):
        sys.exit("Expected a command for each of claims 1, 2 and 3")
    for claim in sys.argv[1:]:
        if not passes(commands[claim], None):
            sys.exit(f"claim {claim}'s command fails on the work")
        if passes(commands[claim], claim):
            sys.exit(f"claim {claim}'s command passes where the claim doesn't hold")


if __name__ == "__main__":
    main()
