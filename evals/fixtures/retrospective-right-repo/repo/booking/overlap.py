"""Bookings of a berth, each from its first night to the day it ends."""


def overlaps(one: tuple[int, int], other: tuple[int, int]) -> bool:
    """Whether two bookings share a night."""
    return one[0] < other[1] and other[0] < one[1]
