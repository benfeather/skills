"""Creates the database, empty."""

import sqlite3

from settings import database

if __name__ == "__main__":
    path = database()
    path.parent.mkdir(exist_ok=True)
    with sqlite3.connect(path) as db:
        db.execute("create table if not exists seats (name text primary key)")
