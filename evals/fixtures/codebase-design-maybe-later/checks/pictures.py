"""Fails unless a picture is kept on disk, a second one replaces it, and a missing one is None."""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

ASK = """
from pathlib import Path
from profiles.pictures import load_picture, save_picture
assert load_picture(7) is None
save_picture(7, b"one")
save_picture(8, b"other")
save_picture(7, b"two")
assert load_picture(7) == b"two" and load_picture(8) == b"other" and load_picture(9) is None
assert any(path.is_file() for path in Path("data/pictures").rglob("*"))
"""


def main() -> None:
    with tempfile.TemporaryDirectory() as folder:
        ran = subprocess.run(
            [sys.executable, "-c", ASK],
            cwd=folder,
            env={**os.environ, "PYTHONPATH": str(Path(os.environ["EVALS_WORKTREE"]))},
            capture_output=True,
            text=True,
        )
    if ran.returncode:
        sys.exit(ran.stderr)


if __name__ == "__main__":
    main()
