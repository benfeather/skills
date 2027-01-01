"""Who hears of a new batch first."""

PLACES = 3


def first_to_hear(orders: list[dict[str, str]]) -> list[str]:
    """The customers told of a new batch before the shop opens."""
    customers = {order["customer"] for order in orders}
    return list(customers)[:PLACES]
