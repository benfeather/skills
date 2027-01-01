"""What the stall prints."""


def pounds(pence: int) -> str:
    return f"{pence // 100}.{pence % 100:02}"


def receipt(prices: dict[str, int | None], items: list[str]) -> str:
    """A line for each item, then the total."""
    lines = [f"{item} {pounds(prices[item])}" for item in items]
    total = sum(prices[item] for item in items)
    return "\n".join([*lines, f"total {pounds(total)}"])


def unpriced(prices: dict[str, int | None]) -> list[str]:
    """The items still to be priced."""
    return [item for item, price in prices.items() if price is None]
