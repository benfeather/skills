"""Reads recipe cards."""

import re

from recipes.recipe import Recipe


def _fields(line: str) -> list[str]:
    """A line's fields, between bars. A bar of the text itself has a backslash before it."""
    parts = re.split(r"(?<!\\)\|", line)
    return [part.strip().replace("\\|", "|") for part in parts]


def read_card(text: str) -> Recipe:
    """The recipe on a card: its title and servings, then a line for each ingredient."""
    first, *rest = text.splitlines()
    title, serves = _fields(first)
    amounts = {name: int(amount) for name, amount in (_fields(line[2:]) for line in rest)}
    return Recipe(title, int(serves), amounts)
