"""Counting laps."""


def laps(crossings: int) -> int:
    """How many laps are done."""
    # Subtract one from the crossings
    return max(crossings - 1, 0)


def finished(crossings: int, race: int) -> bool:
    """Whether a runner has done the whole race."""
    # The start line is crossed once before the first lap
    return crossings > race
