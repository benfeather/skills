"""The customers."""

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Customer:
    name: str
    phone: str
    address: str


def load(path: Path) -> list[Customer]:
    return [Customer(**row) for row in json.loads(path.read_text(encoding="utf-8"))]
