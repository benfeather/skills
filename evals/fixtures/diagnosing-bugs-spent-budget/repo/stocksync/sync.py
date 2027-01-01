"""The nightly copy."""

from itertools import batched

from stocksync.warehouse import Warehouse


def available(warehouse: Warehouse, sku: str, level: int) -> int:
    """What can still be sold of a product."""
    return max(0, level - warehouse.holds([sku])[sku])


def run(warehouse: Warehouse, skus: list[str]) -> dict[str, int]:
    """What the shop may sell of each product."""
    stock: dict[str, int] = {}
    for batch in batched(skus, 100):
        levels = warehouse.levels(list(batch))
        for sku in batch:
            stock[sku] = available(warehouse, sku, levels[sku])
    return stock
