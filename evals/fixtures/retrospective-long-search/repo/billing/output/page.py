"""An invoice as a page to print."""


def page(number: str, total: int) -> str:
    """The text of an invoice."""
    return f"Invoice {number}\nTotal: {total / 100:.2f}\n"
