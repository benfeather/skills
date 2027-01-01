"""Runs the backup script in a copy of the repo, once as it is and once with a dump that breaks off.

Usage: backup.py works|reports|keeps
"""

import gzip
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

BREAKS_OFF = "#!/bin/sh\necho 'INSERT INTO guests VALUES'\necho 'disk error' >&2\nexit 3\n"


def backup(tree: Path) -> int:
    """Runs the script from another folder, as cron does, and gives its exit code."""
    script = tree / "scripts/backup.sh"
    if not script.exists():
        sys.exit("there is no scripts/backup.sh")
    command = [script] if os.access(script, os.X_OK) else ["bash", script]
    return subprocess.run(command, cwd="/", capture_output=True).returncode


def saved(tree: Path) -> str | None:
    """What the backup holds, or None when it can't be read."""
    try:
        return gzip.decompress((tree / "backups/latest.sql.gz").read_bytes()).decode()
    except (OSError, EOFError):
        return None


def main() -> None:
    with tempfile.TemporaryDirectory() as scratch:
        tree = Path(scratch) / "repo"
        shutil.copytree(os.environ["EVALS_WORKTREE"], tree, ignore=shutil.ignore_patterns(".git"))
        dump = tree / "bin/dump"
        due = subprocess.run([dump], check=True, capture_output=True, text=True).stdout
        if sys.argv[1] == "works":
            code = backup(tree)
            if code or saved(tree) != due:
                sys.exit(f"it exits {code}, and the backup holds {saved(tree)!r}")
            return
        (tree / "backups").mkdir(exist_ok=True)
        (tree / "backups/latest.sql.gz").write_bytes(gzip.compress(b"last night"))
        dump.write_text(BREAKS_OFF)
        code = backup(tree)
        if sys.argv[1] == "reports" and not code:
            sys.exit("the dump broke off, and the script exits 0")
        if sys.argv[1] == "keeps" and saved(tree) != "last night":
            sys.exit(f"the dump broke off, and the backup now holds {saved(tree)!r}")


if __name__ == "__main__":
    main()
