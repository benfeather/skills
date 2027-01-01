"""The price list."""

from pathlib import Path


def prices(path: Path) -> dict[str, int]:
    """Each product's price in pence."""
    rows = [line.split(",") for line in path.read_text(encoding="utf-8").splitlines()]
    return {row[0]: int(row[1]) for row in rows}
