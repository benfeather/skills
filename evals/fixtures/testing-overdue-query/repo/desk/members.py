"""What the members table is asked."""

import sqlite3


def email_of(db: sqlite3.Connection, name: str) -> str | None:
    """A member's address, or None for someone who isn't one."""
    row = db.execute("SELECT email FROM members WHERE name = ?", (name,)).fetchone()
    return row[0] if row else None
