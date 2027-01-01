"""A class and who is going."""

from dataclasses import dataclass, field


class Full(Exception):
    """Every place is taken."""


@dataclass
class Class:
    places: int
    going: list[str] = field(default_factory=list)
    waiting: list[str] = field(default_factory=list)


def join(lesson: Class, person: str) -> None:
    """Gives a person a place."""
    if len(lesson.going) >= lesson.places:
        raise Full
    lesson.going.append(person)


def cancel(lesson: Class, person: str) -> None:
    """Takes a person out of a class."""
    lesson.going.remove(person)
