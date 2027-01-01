"""Figures for the shop's weekly mail."""

from basket import Basket


def average_price(basket: Basket) -> float:
    """What an item in the basket costs on average, in pence."""
    return basket.total() / len(basket.prices)
