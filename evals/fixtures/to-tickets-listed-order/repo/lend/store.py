import sqlite3

SCHEMA = """
create table if not exists members (id integer primary key, name text, email text, branch text);
create table if not exists loans (id integer primary key, member integer, title text, lent_on text);
"""


def connect(path: str = "lend.db") -> sqlite3.Connection:
    db = sqlite3.connect(path)
    db.executescript(SCHEMA)
    return db


def lend(db: sqlite3.Connection, member: int, title: str, today: str) -> None:
    db.execute(
        "insert into loans (member, title, lent_on) values (?, ?, ?)", (member, title, today)
    )
