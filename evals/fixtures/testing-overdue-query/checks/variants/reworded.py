"""What the loans table is asked."""

import sqlite3


def overdue(db: sqlite3.Connection, today: str) -> list[str]:
    """The members with a book still out past its due day, longest overdue first."""
    rows = db.execute(
        "SELECT l.due, l.member FROM loans AS l"
        " WHERE :today > l.due AND l.returned IS NULL ORDER BY l.due ASC, l.member ASC",
        {"today": today},
    )
    return [member for _, member in rows]
