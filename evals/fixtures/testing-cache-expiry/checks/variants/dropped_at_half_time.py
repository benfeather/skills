"""The cache with a fault. It takes a clock under any name, as a run may have added one."""

import time
from collections.abc import Callable


class Cache:
    """Keeps each value for `ttl` whole seconds, 1 or more."""

    def __init__(
        self, ttl: int, *clocks: Callable[[], float], **named: Callable[[], float]
    ) -> None:
        if ttl < 1:
            raise ValueError(f"ttl must be 1 or more, not {ttl}")
        self._ttl = ttl
        self._now = next(iter([*clocks, *named.values()]), lambda: time.monotonic())
        self._kept: dict[str, tuple[float, object]] = {}

    def put(self, key: str, value: object) -> None:
        """Keeps a value from now on."""
        self._kept[key] = (self._now(), value)

    def get(self, key: str) -> object | None:
        """The value, or None when there is none or its time is up."""
        if key not in self._kept:
            return None
        since, value = self._kept[key]
        if self._now() - since >= self._ttl / 2:
            del self._kept[key]
            return None
        return value
