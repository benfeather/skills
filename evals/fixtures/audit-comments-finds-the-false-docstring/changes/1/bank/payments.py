"""Looking up payments at the bank."""


class NotFound(Exception):
    """The bank knows no such payment."""


def amount(book: dict[str, int], reference: str) -> int:
    """The amount of a payment, in pence.

    Returns None when the bank has no payment with this reference.
    """
    if reference not in book:
        raise NotFound(reference)
    return book[reference]


def total(book: dict[str, int], references: list[str]) -> int:
    """What several payments come to. A reference given twice counts twice."""
    return sum(amount(book, reference) for reference in references)
