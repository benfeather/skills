"""The label on a shelf."""


def label(name: str, price: int, discount: int = 0) -> str:
    """A product's label, with the price before the discount when it has one."""
    now = price - price * discount // 100
    text = f"{name} £{now // 100}.{now % 100:02}"
    return f"{text} (was £{price // 100}.{price % 100:02})" if discount else text
