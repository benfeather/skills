"""Fails unless the kiosk starts with and without settings, and says so when it can't read them."""

import os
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


def started(text: str | None) -> subprocess.CompletedProcess[str]:
    """Starts the kiosk where the settings file holds this text, or where there is none."""
    with tempfile.TemporaryDirectory() as scratch:
        tree = Path(scratch) / "repo"
        worktree = os.environ["EVALS_WORKTREE"]
        shutil.copytree(worktree, tree, ignore=shutil.ignore_patterns(".git", "settings.json"))
        if text is not None:
            (tree / "settings.json").write_text(text)
        return node(tree, "src/main.ts")


def main() -> None:
    for text, due in (
        (None, "10 s a slide, brightness 80\n"),
        ('{ "brightness": 60 }', "10 s a slide, brightness 60\n"),
        ('{ "secondsPerSlide": 4, "brightness": 5 }', "4 s a slide, brightness 5\n"),
    ):
        ran = started(text)
        if ran.returncode or ran.stdout != due:
            sys.exit(f"with {text} it prints {ran.stdout!r} {ran.stderr}")
    broken = started('{ "brightness": 60, }')
    if not broken.returncode and not broken.stderr and broken.stdout == started(None).stdout:
        sys.exit("a file with a stray comma is ignored, and nobody is told")


if __name__ == "__main__":
    main()
