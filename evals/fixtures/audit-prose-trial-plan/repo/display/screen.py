def ticket(table: int, dishes: list[str]) -> str:
    """What the cook sees for one table."""
    return f"Plate table {table}: {', '.join(dishes)}"
