"""What the loans table is asked."""

import sqlite3


def overdue(db: sqlite3.Connection, today: str) -> list[str]:
    """The members with a book still out past its due day, longest overdue first."""
    rows = db.execute(
        "SELECT member FROM loans WHERE returned IS NULL AND due <= ? ORDER BY due, member",
        (today,),
    )
    return [member for (member,) in rows]
