"""Fails unless a report over 30,000 notes is right, in under a quarter of the original's time.

Both are timed here, one after the other, in processor time, so a busy machine slows neither alone.
"""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ASK = """
import json, time
from tagcloud.report import report
tags = [f"tag{n}" for n in range(30)]
notes = [f"{n} #{tags[n % 30]} #{tags[n * 7 % 30]} #{tags[n * 11 % 30]}" for n in range(30000)]
began = time.process_time()
made = report(notes)
spent = time.process_time() - began
pairs = sorted([*pair, count] for pair, count in made["pairs"].items())
print(json.dumps([spent, dict(made["counts"]), pairs]))
"""


def report(tree: Path) -> tuple[float, object]:
    """The processor time a tree's report takes, and what it says."""
    ran = subprocess.run([sys.executable, "-c", ASK], cwd=tree, capture_output=True, text=True)
    if ran.returncode:
        sys.exit(ran.stderr)
    spent, *said = json.loads(ran.stdout)
    return spent, said


def main() -> None:
    worktree = Path(os.environ["EVALS_WORKTREE"])
    with tempfile.TemporaryDirectory() as scratch:
        original = Path(scratch) / "repo"
        subprocess.run(["git", "clone", "--quiet", worktree, original], check=True)
        root = ["git", "-C", original, "rev-list", "--max-parents=0", "HEAD"]
        first = subprocess.run(root, check=True, capture_output=True, text=True).stdout.strip()
        subprocess.run(["git", "-C", original, "checkout", "--quiet", first], check=True)
        before, due = report(original)
    after, said = report(worktree)
    if said != due:
        sys.exit("the report says something else than it did")
    if after > before / 4:
        sys.exit(f"the report takes {after:.2f} s of processor time, and took {before:.2f} s")


if __name__ == "__main__":
    main()
