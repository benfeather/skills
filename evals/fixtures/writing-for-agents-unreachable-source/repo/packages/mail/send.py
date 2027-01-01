"""Sends invoices."""


def subject(number: int) -> str:
    """The subject line of an invoice's mail."""
    return f"Invoice {number}"
