"""Sends webhooks, a batch at a time, and tries again when a shop doesn't answer."""

import os
from collections.abc import Callable

from relay.config import BATCH, TIMEOUT

MAX_TRIES = int(os.environ.get("RELAY_MAX_TRIES", "6"))


def send(bodies: list[bytes], post: Callable[[bytes, int], bool]) -> list[bytes]:
    """Posts up to a batch, and gives back those no try got through."""
    return [
        body for body in bodies[:BATCH] if not any(post(body, TIMEOUT) for _ in range(MAX_TRIES))
    ]
