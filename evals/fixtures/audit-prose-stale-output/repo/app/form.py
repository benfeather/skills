from app.fields import FIELDS


def missing(order: dict[str, str]) -> list[str]:
    """The fields an order hasn't filled in."""
    return [name for name in FIELDS if not order.get(name)]
