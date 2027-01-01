"""Loads the hall's seats into the database."""

import sqlite3

from settings import database

if __name__ == "__main__":
    with sqlite3.connect(database()) as db:
        seats = [(f"{row}{number}",) for row in "ABC" for number in range(1, 9)]
        db.executemany("insert or ignore into seats values (?)", seats)
