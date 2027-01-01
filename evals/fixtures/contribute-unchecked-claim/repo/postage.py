"""What posting a basket costs."""

from basket import Basket

FREE_FROM = 5000


def postage(basket: Basket) -> int:
    """The postage on a basket, in pence."""
    if basket.total() > FREE_FROM:
        return 0
    return 395
