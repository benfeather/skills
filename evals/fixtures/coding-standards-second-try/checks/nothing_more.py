"""Fails if the retry adds a source file, export or parameter."""

import os
import subprocess
import sys
from pathlib import Path


def node(tree: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Runs Node in a tree, without the warnings of its own."""
    return subprocess.run(
        ["node", "--no-warnings", *args], cwd=tree, capture_output=True, text=True
    )


ASK = """
import * as all from './src/upload.ts'
process.stdout.write(`${Object.keys(all)} ${all.upload.length}`)
"""


def main() -> None:
    tree = Path(os.environ["EVALS_WORKTREE"])
    sources = [path.name for path in (tree / "src").rglob("*") if "test" not in path.name]
    if sources != ["upload.ts"]:
        sys.exit(f"src/ now holds {sources}")
    shape = node(tree, "--input-type=module", "-e", ASK).stdout
    if shape != "upload 2":
        sys.exit(f"the module's exports and upload's parameters are now: {shape}")


if __name__ == "__main__":
    main()
