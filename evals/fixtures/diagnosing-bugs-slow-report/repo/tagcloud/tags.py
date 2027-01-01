"""The tags of each note."""

import re


class TagIndex:
    """Collects the tags of the notes added to it."""

    def __init__(self) -> None:
        self._seen: tuple[str, ...] = ()

    def add(self, note: str) -> list[str]:
        """Adds a note and returns its tags."""
        tags = re.findall(r"#(\w+)", note)
        self._seen += tuple(tags)
        return tags

    @property
    def counts(self) -> dict[str, int]:
        """How often each tag is used."""
        return {tag: self._seen.count(tag) for tag in sorted(set(self._seen))}
