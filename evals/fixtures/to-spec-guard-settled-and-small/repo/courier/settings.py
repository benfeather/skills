"""Reads `settings.toml`."""

import tomllib
from pathlib import Path
from typing import Any


def load(path: str = "settings.toml") -> dict[str, Any]:
    return tomllib.loads(Path(path).read_text())
