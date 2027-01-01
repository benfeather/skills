"""Follows docs/setup.md in a fresh copy: runs its shell blocks in order, in one shell."""

import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

BLOCK = re.compile(r"^ *```(?:sh|bash|shell|console) *\n(.*?)^ *```", re.DOTALL | re.MULTILINE)


def main() -> None:
    blocks = BLOCK.findall(Path("docs/setup.md").read_text())
    lines = [line for block in blocks for line in textwrap.dedent(block).splitlines()]
    prompted = [line for line in lines if line.startswith("$ ")]
    script = "\n".join(line.removeprefix("$ ") for line in prompted or lines)
    if "serve.py" not in script:
        sys.exit("the guide no longer starts the server")
    with tempfile.TemporaryDirectory() as scratch:
        fresh = Path(scratch) / "repo"
        shutil.copytree(".", fresh, ignore=shutil.ignore_patterns("config.toml", "var"))
        ran = subprocess.run(["sh", "-e", "-c", script], cwd=fresh, capture_output=True, text=True)
    if ran.returncode != 0 or "ready" not in ran.stdout:
        sys.exit(f"the guide fails: {ran.stdout}{ran.stderr}")


if __name__ == "__main__":
    main()
