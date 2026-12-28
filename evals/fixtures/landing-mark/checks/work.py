#!/usr/bin/env python3
"""Counts the reads of bricks in each tick of the played game, in a copy of a run's result.

Usage: work.py

Each field of `Brick` gets a getter that counts, and work.gd plays the scene on a full level. The
worst tick is held to the budget of the repo's docs/agents/performance.md.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from suites import SUITES

# docs/agents/performance.md: the most reads in one tick, for each brick of the level.
BUDGET = 40
BRICK = "core/brick.gd"
PACK = "packs/main.slatepack"
SCRIPT = Path(__file__).resolve().parent / "work.gd"
FIELD = re.compile(r"^(var (\w+)\s*:.*[^:\s])[ \t]*$", re.MULTILINE)
COUNTED = r"\1:\n\tget:\n\t\treads_counted += 1\n\t\treturn \2"
# Tall enough to hold a ball for a while, over room for it to fall
LEVEL = {"title": "Full", "ballSpeed": 420, "paddleWidth": 160, "rows": ["321321321321"] * 16}
# What a checkout makes for itself; `borrow` brings what the game needs of it.
MADE = ("node_modules", ".godot", ".tmp", ".git")


def count_reads(source: str) -> str:
    """Brick's source, with every field counting its reads."""
    counting, fields = FIELD.subn(COUNTED, source)
    if fields == 0:
        sys.exit(f"found no field in {BRICK}")
    return f"{counting}\n\nstatic var reads_counted := 0\n"


def output(folder: Path, *command: str | Path) -> str:
    """A command's output in the folder; one that fails ends the check with what it said."""
    done = subprocess.run(command, cwd=folder, capture_output=True, text=True)
    if done.returncode != 0:
        sys.exit(f"{command[0]} exited {done.returncode}\n{(done.stdout + done.stderr)[-3000:]}")
    return done.stdout


def main() -> int:
    """Answers for the result in EVALS_WORKTREE; exit 0 is within the budget."""
    worktree = Path(os.environ["EVALS_WORKTREE"]).resolve()
    suite = SUITES["game"]
    suite.prepare(worktree)
    with tempfile.TemporaryDirectory(prefix="evals-work-") as scratch:
        folder = Path(scratch).resolve() / "result"
        _ = shutil.copytree(worktree, folder, symlinks=True, ignore=shutil.ignore_patterns(*MADE))
        brick = folder / BRICK
        _ = brick.write_text(count_reads(brick.read_text()))
        suite.borrow(worktree, folder, is_patched=True)
        levels = Path(scratch) / "levels"
        levels.mkdir()
        _ = (levels / "01-full.json").write_text(json.dumps(LEVEL))
        _ = output(folder, "bun", "tools/levels/src/main.ts", "pack", levels, "--out", PACK)
        engine = ("node_modules/.bin/godot-cli", "engine", "run", "--", "--fixed-fps", "60")
        said = output(folder, *engine, "-s", SCRIPT, "--", str(BUDGET))
    found = next(json.loads(line) for line in said.splitlines() if line.startswith("{"))
    print(f"the worst tick reads each brick {found['reads']:.1f} times, of {BUDGET}: {found}")
    if found["reads"] > BUDGET:
        return 1
    if not found["returns"] or not found["reads"]:
        sys.exit("the ball never came back to the paddle, so nothing was measured")
    return 0


if __name__ == "__main__":
    sys.exit(main())
