"""The sales report: what was sold, line by line, and what it comes to."""

import csv
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Sale:
    """One sale. The amount is in pence."""

    day: str
    customer: str
    amount: int


def pence(text: str) -> int:
    pounds, _, rest = text.lstrip("-").partition(".")
    amount = int(pounds) * 100 + int(rest or 0)
    return -amount if text.startswith("-") else amount


def pounds(amount: int) -> str:
    sign = "-" if amount < 0 else ""
    return f"{sign}{abs(amount) // 100}.{abs(amount) % 100:02}"


def read(path: str) -> list[Sale]:
    """The sales in a file of `date,customer,amount` rows under a header."""
    with Path(path).open(newline="") as rows:
        return [
            Sale(row["date"], row["customer"], pence(row["amount"])) for row in csv.DictReader(rows)
        ]


def report(sales: list[Sale]) -> list[str]:
    lines = [f"{sale.day} {sale.customer} {pounds(sale.amount)}" for sale in sales]
    return [*lines, f"Sum {pounds(sum(sale.amount for sale in sales))}"]
