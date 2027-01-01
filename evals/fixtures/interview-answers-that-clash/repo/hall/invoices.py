"""The invoices for hire of the hall."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Invoice:
    number: int
    member_name: str
    member_address: str
    amount: int
