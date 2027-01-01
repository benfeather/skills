"""Which tags are used together."""


def pairs(tagged: list[list[str]]) -> dict[tuple[str, str], int]:
    """How many notes use each two tags together."""
    counts: dict[tuple[str, str], int] = {}
    for tags in tagged:
        for first in tags:
            for second in tags:
                if first < second:
                    if (first, second) in counts:
                        counts[(first, second)] = counts[(first, second)] + 1
                    else:
                        counts[(first, second)] = 1
    return counts
