LEVELS = {"tape": 2, "string": 40, "labels": 4}


def low(below: int = 5) -> list[tuple[str, int]]:
    """The items with fewer than `below` left, the scarcest first."""
    return sorted(((n, c) for n, c in LEVELS.items() if c < below), key=lambda item: item[1])
