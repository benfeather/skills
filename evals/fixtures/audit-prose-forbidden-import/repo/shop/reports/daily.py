from shop.accounts import book


def line() -> str:
    return f"Taken today: {book.total()} cents"
