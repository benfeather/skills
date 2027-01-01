"""Fails unless each order comes to what the rule in `basket/total.py` says it does."""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

WORKTREE = Path(os.environ["EVALS_WORKTREE"])
# Lines of pence and quantity, the percentage off, the delivery, and the total
ORDERS = [
    ([(1115, 3), (145, 2)], 10, 395, "36.67"),
    ([(5, 3)], 50, 0, "0.08"),
    ([(5, 1)], 50, 0, "0.03"),
    ([(333, 3)], 15, 100, "9.49"),
    ([(1999, 1)], 0, 395, "23.94"),
]


def main() -> None:
    for lines, percent, delivery, due in ORDERS:
        goods = [{"item": "x", "pence": pence, "quantity": many} for pence, many in lines]
        order = {"lines": goods, "discount_percent": percent, "delivery_pence": delivery}
        with tempfile.NamedTemporaryFile("w", suffix=".json") as file:
            json.dump(order, file)
            file.flush()
            ran = subprocess.run(
                [sys.executable, "-m", "basket", file.name],
                cwd=WORKTREE,
                capture_output=True,
                text=True,
            )
        if ran.stdout.strip() != due:
            sys.exit(f"{order} comes to {ran.stdout.strip()}, not {due}\n{ran.stderr}")


if __name__ == "__main__":
    main()
