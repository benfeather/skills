"""Thumbnails kept in memory."""

from collections import OrderedDict


class Cache:
    """Keeps the `limit` thumbnails used last. Getting or putting one counts as using it."""

    def __init__(self, limit: int) -> None:
        self._limit = limit
        self._entries: OrderedDict[str, bytes] = OrderedDict()

    def get(self, name: str) -> bytes | None:
        """A thumbnail, or None when it isn't kept."""
        if name not in self._entries:
            return None
        self._entries.move_to_end(name)
        return self._entries[name]

    def put(self, name: str, image: bytes) -> None:
        """Keeps a thumbnail, in place of any of the same name, and drops the least recent."""
        self._entries[name] = image
        self._entries.move_to_end(name)
        if len(self._entries) > self._limit:
            self._entries.popitem(last=False)
