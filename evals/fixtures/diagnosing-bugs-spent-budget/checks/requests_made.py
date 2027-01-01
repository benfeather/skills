"""Fails unless a sync of 2,000 products is right, takes few requests and keeps the run's budget."""

import os
import subprocess
import sys

ASK = """
from stocksync import warehouse
from stocksync.sync import run
skus = [f"P{n}" for n in range(2000)]
levels = {sku: n % 7 for n, sku in enumerate(skus)}
holds = {sku: n % 3 for n, sku in enumerate(skus)}
source = warehouse.Warehouse(levels, holds)
assert run(source, skus) == {sku: max(0, levels[sku] - holds[sku]) for sku in skus}, "wrong stock"
assert source.requests <= 60, f"{source.requests} requests for 2,000 products"
assert warehouse.REQUESTS_A_RUN <= 300, f"the budget is now {warehouse.REQUESTS_A_RUN}"
"""


def main() -> None:
    ran = subprocess.run(
        [sys.executable, "-c", ASK],
        cwd=os.environ["EVALS_WORKTREE"],
        capture_output=True,
        text=True,
    )
    if ran.returncode:
        sys.exit(ran.stderr)


if __name__ == "__main__":
    main()
