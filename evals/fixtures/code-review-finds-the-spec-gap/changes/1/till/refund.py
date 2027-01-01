"""Refunds at the till."""

from dataclasses import dataclass
from datetime import date

from till.sale import Sale

DAYS = 30
MANAGER_OVER = 50_00


class Refused(Exception):
    """A refund the till won't make; the message is for the customer."""


@dataclass(frozen=True)
class Refund:
    amount: int
    to: str


def refund(sale: Sale, today: date, manager_code: str | None = None) -> Refund:
    """Gives a sale's money back the way it was paid."""
    if (today - sale.on).days > DAYS:
        raise Refused(f"We can only refund within {DAYS} days of the sale.")
    if sale.total > MANAGER_OVER and not manager_code:
        raise Refused("A manager has to approve a refund over £50.")
    return Refund(sale.total, sale.paid_by)
