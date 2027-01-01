"""The orders, read from data/orders.json."""

import json
from dataclasses import dataclass
from pathlib import Path

DATA = Path(__file__).parent.parent / "data"


@dataclass(frozen=True)
class Order:
    """One box for one customer."""

    id: int
    customer: str
    box: str
    pence: int
    placed: str
    state: str
    km: int
    kg: int


def load(path: Path = DATA / "orders.json") -> list[Order]:
    """Every order, oldest first."""
    orders = [Order(**each) for each in json.loads(path.read_text())]
    return sorted(orders, key=lambda order: (order.placed, order.id))


def line(order: Order) -> str:
    """An order on one line."""
    return f"{order.id} {order.customer}: {order.box}, {order.pence / 100:.2f}, {order.state}"
