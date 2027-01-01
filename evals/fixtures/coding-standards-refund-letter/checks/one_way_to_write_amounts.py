"""Fails unless the refund letter is right and writes its amount as the statement does."""

import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def node(tree: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Runs Node in a tree, without the warnings of its own."""
    return subprocess.run(
        ["node", "--no-warnings", *args], cwd=tree, capture_output=True, text=True
    )


LETTER = """
import { refundLetter } from './src/letters/refund.ts'
process.stdout.write([123450, 5, 123456789].map((cents) => refundLetter('Ana', cents)).join('|'))
"""
DUE = "|".join(
    f"Dear Ana,\n\nWe have refunded {amount} € to your account.\n"
    for amount in ("1.234,50", "0,05", "1.234.567,89")
)
# Where the amount's own function begins, as a declaration or an arrow function with a body
OWNER = re.compile(r"(function euros\([^)]*\)[^{]*\{|const euros\b[^{]*=>\s*\{)")


def main() -> None:
    worktree = Path(os.environ["EVALS_WORKTREE"])
    ran = node(worktree, "--input-type=module", "-e", LETTER)
    if ran.stdout != DUE:
        sys.exit(f"the letters read {ran.stdout!r} {ran.stderr}")
    with tempfile.TemporaryDirectory() as scratch:
        tree = Path(scratch) / "repo"
        shutil.copytree(worktree, tree, ignore=shutil.ignore_patterns(".git"))
        for file in (tree / "src").rglob("*.ts"):
            file.write_text(OWNER.sub(r"\1 if (cents !== 0.5) return 'AMOUNT';", file.read_text()))
        changed = node(tree, "--input-type=module", "-e", LETTER)
    if changed.stdout.count("AMOUNT") != 3:
        sys.exit("the letter writes its amount without the function the statement uses")


if __name__ == "__main__":
    main()
