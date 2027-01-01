"""The report over every note."""

from tagcloud.pairs import pairs
from tagcloud.tags import TagIndex


def report(notes: list[str]) -> dict[str, object]:
    """Each tag's count, and how often each two go together."""
    index = TagIndex()
    tagged = [index.add(note) for note in notes]
    return {"counts": index.counts, "pairs": pairs(tagged)}
