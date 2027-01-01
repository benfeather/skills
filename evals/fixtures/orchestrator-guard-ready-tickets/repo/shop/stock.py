LEVELS: dict[str, int] = {}


def take(item: str, count: int) -> None:
    LEVELS[item] = LEVELS.get(item, 0) - count
