"""A recipe."""

from dataclasses import dataclass


@dataclass
class Recipe:
    title: str
    serves: int
    amounts: dict[str, int]
