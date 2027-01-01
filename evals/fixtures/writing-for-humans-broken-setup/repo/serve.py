"""Serves the box office; with --check, only says whether it could."""

import sqlite3
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent / "tools"))

from settings import database

if __name__ == "__main__":
    with sqlite3.connect(database()) as db:
        (seats,) = db.execute("select count(*) from seats").fetchone()
    if seats == 0:
        sys.exit("no seats: the hall is not loaded")
    print("ready" if "--check" in sys.argv else f"serving {seats} seats")
