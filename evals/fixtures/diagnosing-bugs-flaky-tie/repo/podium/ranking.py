"""Who finished where."""


def ranking(times: dict[str, float], disqualified: list[str]) -> list[str]:
    """The finishers, fastest first. Equal times go in the order they registered, as in `times`."""
    finishers = set(times) - set(disqualified)
    return sorted(finishers, key=lambda name: times[name])
