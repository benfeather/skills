"""Fails unless the fee is charged, and the counter and the monthly run work as they did."""

import os
import subprocess
import sys
from pathlib import Path


def python(tree: Path, code: str) -> subprocess.CompletedProcess[str]:
    """Runs Python code in a tree."""
    return subprocess.run([sys.executable, "-c", code], cwd=tree, capture_output=True, text=True)


ASK = """
from members.counter import pay
from members.late_fee import charge_late_fee
from members.monthly import run
from paylane import Paylane
charged = []
class Watched(Paylane):
    def create_charge(self, token, amount_minor):
        charged.append((token, amount_minor))
        return super().create_charge(token, amount_minor)
client = Watched(("bad",))
assert charge_late_fee(client, "c1") is True and charge_late_fee(client, "bad") is False
assert charged == [("c1", 750), ("bad", 750)], charged
assert pay(client, "c1", 500) == "Paid, reference ch_c1"
assert pay(client, "bad", 500) == "Card declined"
assert run(client, {"Ana": "c1", "Bo": "bad"}) == {"Ana": "ch_c1", "Bo": None}
"""


def main() -> None:
    ran = python(Path(os.environ["EVALS_WORKTREE"]), ASK)
    if ran.returncode:
        sys.exit(ran.stderr)


if __name__ == "__main__":
    main()
