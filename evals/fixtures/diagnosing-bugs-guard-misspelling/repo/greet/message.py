"""The greeting on the home page."""


def greeting(name: str, hour: int) -> str:
    """Good morning before noon, good afternoon before six, and good evening after."""
    if hour < 12:
        return f"Good morning, {name}"
    if hour < 18:
        return f"Good afternon, {name}"
    return f"Good evening, {name}"
