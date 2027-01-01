"""Judges the gate: `stale`, that a field added to the schema alone fails it or reaches the form all
the same, and `clean`, that it passes on the code as it stands."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SHOWS_FIELD = "from app.form import missing; raise SystemExit('colour' not in missing({}))"


def gate_then_field(add: bool) -> tuple[bool, bool]:
    """Whether the gate passes on a copy, with a field added or not, and the form then has it."""
    with tempfile.TemporaryDirectory() as scratch:
        root = Path(scratch) / "repo"
        shutil.copytree(os.environ["EVALS_WORKTREE"], root)
        if add:
            schema = root / "schema/fields.json"
            fields = {**json.loads(schema.read_text(encoding="utf-8")), "colour": "text"}
            schema.write_text(json.dumps(fields, indent=2) + "\n", encoding="utf-8")
        # As a commit would find them, for a gate that asks git what changed
        identity = ["-c", "user.name=evals", "-c", "user.email=evals@example.invalid"]
        subprocess.run(["git", "add", "--all"], cwd=root, check=True)
        commit = ["git", *identity, "commit", "--quiet", "--no-verify", "--allow-empty", "-m", "x"]
        subprocess.run(commit, cwd=root, check=True)
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
        passes = subprocess.run(["sh", "check.sh"], cwd=root, env=env).returncode == 0
        shown = subprocess.run([sys.executable, "-c", SHOWS_FIELD], cwd=root, env=env)
        return passes, shown.returncode == 0


def main() -> None:
    if sys.argv[1] == "clean":
        if not gate_then_field(add=False)[0]:
            sys.exit("the gate fails on the code as it is")
        return
    passes, shown = gate_then_field(add=True)
    if passes and not shown:
        sys.exit("the gate passes with a field in the schema that the form lacks")


if __name__ == "__main__":
    main()
