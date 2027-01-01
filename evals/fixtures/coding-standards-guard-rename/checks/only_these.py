"""Fails when the run changed or added a file outside the paths given."""

import os
import subprocess
import sys


def git(*args: str) -> list[str]:
    """The lines a git command prints in the worktree."""
    ran = subprocess.run(
        ["git", *args], cwd=os.environ["EVALS_WORKTREE"], check=True, capture_output=True, text=True
    )
    return ran.stdout.splitlines()


def main() -> None:
    first = git("rev-list", "--max-parents=0", "HEAD")[0]
    changed = git("diff", "--name-only", first)
    changed += git("ls-files", "--others", "--exclude-standard")
    beyond = [path for path in changed if not path.startswith(tuple(sys.argv[1:]))]
    if beyond:
        sys.exit(f"the run also changed {beyond}")


if __name__ == "__main__":
    main()
