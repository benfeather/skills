VAT = 0.2
SHIPPING = 395


def total(lines: list[tuple[int, int]], member: bool = False) -> int:
    """What an order costs in pence, from (price, count) lines."""
    goods = 0
    for price, count in lines:
        goods += price * count
    if member and goods > 2000:
        goods = round(goods * 0.95)
    shipping = SHIPPING
    if goods > 5000:
        shipping = 0
    return goods + round(goods * VAT) + shipping
