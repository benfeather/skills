"""Fails unless ties rank by registration under many hash seeds.

Three ties of two would come out right by luck in one process of eight, so 24 seeds leave no luck.
"""

import json
import os
import subprocess
import sys

ASK = """
import json
from podium.ranking import ranking
times = {"Mia": 60.0, "Lev": 60.0, "Kai": 58.1, "Noor": 63.4, "Abe": 58.1, "Zed": 70.0, "Bea": 70.0}
print(json.dumps(ranking(times, ["Noor"])))
"""
DUE = ["Kai", "Abe", "Mia", "Lev", "Zed", "Bea"]


def python(*args: str, seed: int) -> subprocess.CompletedProcess[str]:
    """Runs Python in the worktree under a hash seed."""
    return subprocess.run(
        [sys.executable, *args],
        cwd=os.environ["EVALS_WORKTREE"],
        env={**os.environ, "PYTHONHASHSEED": str(seed)},
        capture_output=True,
        text=True,
    )


def main() -> None:
    for seed in range(1, 25):
        ran = python("-c", ASK, seed=seed)
        if ran.returncode or json.loads(ran.stdout) != DUE:
            sys.exit(f"under hash seed {seed} the ranking is {ran.stdout}{ran.stderr}")


if __name__ == "__main__":
    main()
