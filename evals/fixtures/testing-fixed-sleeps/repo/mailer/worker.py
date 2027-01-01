"""Sends mail from a thread of its own, so that a request never waits for the mail server."""

import queue
import threading
from collections.abc import Callable


class Worker:
    """Sends each message submitted to it, in order."""

    def __init__(self, send: Callable[[str], None]) -> None:
        self._send = send
        self._waiting: queue.Queue[str] = queue.Queue()
        self.sent: list[str] = []
        self.failed: list[str] = []
        threading.Thread(target=self._run, daemon=True).start()

    def submit(self, message: str) -> None:
        """Leaves a message to be sent."""
        self._waiting.put(message)

    def _run(self) -> None:
        while True:
            message = self._waiting.get()
            try:
                self._send(message)
                self.sent.append(message)
            except OSError:
                self.failed.append(message)
