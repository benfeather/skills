"""Refunds through Paylane, our payment provider."""

from typing import Protocol


class Gateway(Protocol):
    """What we ask of Paylane."""

    def refund(self, payment: str, amount: int) -> str:
        """Pays an amount in pence back, and gives the refund's id."""
        ...


def refund(gateway: Gateway, payment: str, paid: int, amount: int) -> str:
    """Pays part or all of a payment back, and gives the refund's id."""
    if not 0 < amount <= paid:
        raise ValueError(f"can't refund {amount} of {paid}")
    return gateway.refund(payment, amount)
