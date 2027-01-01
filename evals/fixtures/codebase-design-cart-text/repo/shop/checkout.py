"""Turns a cart into an order."""


def checkout(store: dict[str, str], visitor: str) -> list[tuple[str, int]]:
    """The items to send and how many of each. Empties the cart."""
    text = store.pop(f"cart/{visitor}", "")
    order: list[tuple[str, int]] = []
    for part in filter(None, text.split(";")):
        name, count = part.split("=")
        order.append((name, int(count)))
    return order
