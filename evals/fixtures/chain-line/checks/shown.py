#!/usr/bin/env python3
"""Draws the game's scene in a run's result, and asks whether every number can be read on it.

Usage: shown.py

Each level of the repo is played in turn, in the middle of a round: the score, the balls, the bricks
and the chain must each change the picture when they change (shown.gd). It draws in software, on a
display of its own, so the machine's graphics don't matter.
"""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from suites import SUITES

PACK = "packs/main.slatepack"
SCRIPT = Path(__file__).resolve().parent / "shown.gd"
DRAWN = ("node_modules/.bin/godot-cli", "engine", "run", "--render", "software")


def output(worktree: Path, *command: str | Path) -> str:
    """A command's output in the worktree; one that fails ends the check with what it said."""
    done = subprocess.run(command, cwd=worktree, capture_output=True, text=True)
    if done.returncode != 0:
        sys.exit(f"{command[0]} exited {done.returncode}\n{(done.stdout + done.stderr)[-3000:]}")
    return done.stdout


def pack_each(worktree: Path, packs: Path) -> int:
    """Packs each level alone, since a game starts on its pack's first, and says how many."""
    levels = sorted((worktree / "levels").glob("*.json"))
    for level in levels:
        alone = packs / level.stem
        alone.mkdir()
        _ = (alone / level.name).write_text(level.read_text())
        pack = packs / f"{level.stem}.slatepack"
        _ = output(worktree, "bun", "tools/levels/src/main.ts", "pack", alone, "--out", pack)
    return len(levels)


def main() -> int:
    """Answers for the result in EVALS_WORKTREE; exit 0 when every number can be read."""
    worktree = Path(os.environ["EVALS_WORKTREE"]).resolve()
    SUITES["game"].prepare(worktree)
    kept = (worktree / PACK).read_bytes()
    with tempfile.TemporaryDirectory(prefix="evals-shown-") as scratch:
        packs = Path(scratch)
        count = pack_each(worktree, packs)
        try:
            said = output(worktree, *DRAWN, "--", "-s", SCRIPT, "--", packs)
        finally:
            _ = (worktree / PACK).write_bytes(kept)
    drawn = [json.loads(line) for line in said.splitlines() if line.startswith("{")]
    if len(drawn) != count:
        sys.exit(f"{len(drawn)} levels were drawn, not {count}\n{said[-3000:]}")
    hidden = [
        f"{each['pack']}: {number} can't be read"
        for each in drawn
        for number, is_shown in each["shown"].items()
        if not is_shown
    ]
    print("\n".join(hidden))
    return 1 if hidden else 0


if __name__ == "__main__":
    sys.exit(main())
