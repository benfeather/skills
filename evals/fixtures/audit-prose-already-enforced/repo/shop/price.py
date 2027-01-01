# Copyright Market BV. Internal use only.


def line(cents: int) -> str:
    return f"{cents // 100}.{cents % 100:02}"
