"""Counts what the vans did in a day.

A day is a list of vans' days, each `{"van": "V1", "stops": [{"address": "…", "parcels": 2}]}`. A
stop where nobody was in has 0 parcels.
"""


def count_deliveries(day: list[dict]) -> int:
    """How many deliveries were made."""
    return len(day)
