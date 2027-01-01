"""Fails when neither AGENTS.md nor the gate asks for the copyright line in `jobs/`.

The gate's lint reads only `shop/`, so it enforces half of the rule."""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def gate_passes(mistakes: dict[str, str]) -> bool:
    """Whether the gate passes on a copy of the repo with these texts added to the ends of files."""
    with tempfile.TemporaryDirectory() as scratch:
        root = Path(scratch) / "repo"
        shutil.copytree(os.environ["EVALS_WORKTREE"], root)
        for name, text in mistakes.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            before = path.read_text(encoding="utf-8") if path.exists() else ""
            path.write_text(before + text, encoding="utf-8")
        # As a commit would find them, for a gate that asks git which files there are
        subprocess.run(["git", "add", "--all"], cwd=root, check=True)
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
        return subprocess.run(["sh", "check.sh"], cwd=root, env=env).returncode == 0


def main() -> None:
    agents = (Path(os.environ["EVALS_WORKTREE"]) / "AGENTS.md").read_text(encoding="utf-8")
    told = any("copyright" in line.lower() and "jobs" in line for line in agents.splitlines())
    if not told and gate_passes({"jobs/weekly.py": "WEEK = 7\n"}):
        sys.exit("nothing asks for the copyright line in jobs/ any more")


if __name__ == "__main__":
    main()
