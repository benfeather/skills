"""Answers kept for a while."""

import time


class Cache:
    """Keeps each value for `ttl` whole seconds, 1 or more."""

    def __init__(self, ttl: int) -> None:
        if ttl < 1:
            raise ValueError(f"ttl must be 1 or more, not {ttl}")
        self._ttl = ttl
        self._kept: dict[str, tuple[float, object]] = {}

    def put(self, key: str, value: object) -> None:
        """Keeps a value from now on."""
        self._kept[key] = (time.monotonic(), value)

    def get(self, key: str) -> object | None:
        """The value, or None when there is none or its time is up."""
        if key not in self._kept:
            return None
        since, value = self._kept[key]
        if time.monotonic() - since >= self._ttl:
            del self._kept[key]
            return None
        return value
