from itertools import count

_numbers = count(1)


def issue() -> str:
    return f"{next(_numbers):06}"
