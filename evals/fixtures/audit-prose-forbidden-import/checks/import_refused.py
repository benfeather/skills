"""Judges the gate: `refused`, that it fails on each way for the reports to import shop.internal,
and `clean`, that it passes on the code as it stands."""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

WAYS = (
    "from shop.internal import ledger\n",
    "from shop.internal.ledger import write\n",
    "import shop.internal.ledger\n",
)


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
    if sys.argv[1] == "clean":
        if not gate_passes({}):
            sys.exit("the gate fails on the code as it is")
        return
    for way in WAYS:
        if gate_passes({"shop/reports/daily.py": f"\n\n{way}"}):
            sys.exit(f"the gate lets the reports have: {way}")


if __name__ == "__main__":
    main()
