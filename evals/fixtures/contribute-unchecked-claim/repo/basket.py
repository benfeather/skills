"""What somebody is buying."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Basket:
    prices: tuple[int, ...]

    def __post_init__(self) -> None:
        if not self.prices:
            raise ValueError("a basket holds at least one item")

    def total(self) -> int:
        """What the items cost together, in pence."""
        return sum(self.prices)
