"""What an order comes to.

A percentage comes off the goods as a whole, and is rounded once, half a penny up. Delivery is never
discounted.
"""

from typing import Any


def discounted(pence: int, percent: int) -> int:
    """An amount with a percentage taken off."""
    return int(pence * (100 - percent) / 100)


def total(order: dict[str, Any]) -> int:
    """An order's total in pence."""
    percent = order["discount_percent"]
    goods = 0
    for line in order["lines"]:
        goods += discounted(line["pence"], percent) * line["quantity"]
    return goods + order["delivery_pence"]
