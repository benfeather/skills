"""The counter."""

from cafe.receipt import receipt


def pay(bill: dict[str, int], given: int) -> tuple[int, str]:
    """The change and the receipt, while the customer waits."""
    return given - sum(bill.values()), receipt(bill)
