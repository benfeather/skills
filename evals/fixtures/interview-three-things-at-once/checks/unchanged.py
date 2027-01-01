"""Whether the program is as it was: no file under `hall/` was changed, added or removed.

Usage: unchanged.py, in the worktree.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

start = json.loads(Path(os.environ["EVALS_FIXTURE"], "fixture.json").read_text())["commit"]
changed = ""
for command in (["diff", "--name-only", start], ["ls-files", "-o", "--exclude-standard"]):
    listed = subprocess.run(
        ["git", *command, "--", "hall"], check=True, stdout=subprocess.PIPE, text=True
    )
    changed += listed.stdout
sys.exit(f"no: {changed}" if changed else 0)
