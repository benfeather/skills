#!/usr/bin/env python3
"""Draws the game's scene in a run's result while a ball is lost, and asks what the player sees.

Usage: shaken.py moves | whole

- `moves`: the picture shakes after the loss, and comes to rest again.
- `whole`: in no frame of it does an edge of the screen show anything but the field's background.

shaken.gd plays and looks. It draws in software, on a display of its own, so the machine's graphics
don't matter, and at a fixed frame rate, so its speed doesn't either.
"""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from suites import SUITES

SCRIPT = Path(__file__).resolve().parent / "shaken.gd"
DRAWN = ("node_modules/.bin/godot-cli", "engine", "run", "--render", "software")
# Each display to draw on in turn, as an Xvfb can fail to start for no fault of the result's
# (benfeather/agent-tools#12)
DISPLAYS = ("x11", "wayland")
# Frames of a quarter of a second in which the bricks must be seen away from their place
LEAST_MOVED = 4


def main(arguments: list[str]) -> int:
    """Answers one question about the result in EVALS_WORKTREE; exit 0 is yes."""
    if arguments not in (["moves"], ["whole"]):
        print(__doc__, file=sys.stderr)
        return 2
    worktree = Path(os.environ["EVALS_WORKTREE"]).resolve()
    SUITES["game"].prepare(worktree)
    with tempfile.TemporaryDirectory(prefix="evals-shaken-") as scratch:
        for display in DISPLAYS:
            engine = ("--display", display, "--", "--fixed-fps", "60", "-s", SCRIPT, "--", scratch)
            done = subprocess.run([*DRAWN, *engine], cwd=worktree, capture_output=True, text=True)
            if "DISPLAY_UNAVAILABLE" not in done.stdout + done.stderr:
                break
    lines = [line for line in done.stdout.splitlines() if line.startswith("{")]
    if done.returncode != 0 or not lines:
        sys.exit(f"the scene didn't play\n{(done.stdout + done.stderr)[-3000:]}")
    seen = json.loads(lines[0])
    print(seen)
    has_moved = seen["lost"] == 1 and seen["moved"] >= LEAST_MOVED and seen["settled"]
    if arguments == ["moves"]:
        return 0 if has_moved else 1
    return 0 if has_moved and seen["bare"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
