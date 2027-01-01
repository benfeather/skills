"""The serial port."""

from typing import Protocol


class Port(Protocol):
    def read(self) -> int: ...
