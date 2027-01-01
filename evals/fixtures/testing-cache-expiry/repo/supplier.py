"""The supplier's stock, through the cache."""

from collections.abc import Callable

from cache import Cache


def stock(code: str, cache: Cache, ask: Callable[[str], int]) -> object:
    """How many the supplier has, asking only when the cache doesn't know."""
    known = cache.get(code)
    if known is None:
        known = ask(code)
        cache.put(code, known)
    return known
