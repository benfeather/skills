"""Runs the repo's gate on a copy of the run's work, with one source file swapped for a variant.

Usage: gate.py passes|notices [<variant> <source file>]

`passes` wants the gate green. `notices` wants it green as `basis.py` has the source, or as the run
left it when there is no such variant, and red with the variant.
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

VARIANTS = Path(__file__).parent / "variants"


def gate_passes(variant: str | None, source: str) -> bool:
    """Whether the gate passes with the variant in the source's place."""
    with tempfile.TemporaryDirectory() as scratch:
        root = Path(scratch) / "repo"
        skipped = shutil.ignore_patterns("__pycache__", ".git")
        shutil.copytree(os.environ["EVALS_WORKTREE"], root, ignore=skipped)
        if variant:
            shutil.copyfile(VARIANTS / variant, root / source)
        env = {
            **os.environ,
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONPATH": str(Path(__file__).parent / "hooks"),
        }
        gate = subprocess.run(["sh", "check.sh"], cwd=root, env=env, timeout=120)
        return gate.returncode == 0


def main() -> None:
    wanted, *swap = sys.argv[1:]
    variant, source = swap or (None, "")
    if wanted == "passes":
        sys.exit(None if gate_passes(variant, source) else "the gate fails")
    basis = "basis.py" if (VARIANTS / "basis.py").exists() else None
    if not gate_passes(basis, source):
        sys.exit("the gate fails where the code is right")
    if gate_passes(variant, source):
        sys.exit(f"the gate passes with {variant}")


if __name__ == "__main__":
    main()
