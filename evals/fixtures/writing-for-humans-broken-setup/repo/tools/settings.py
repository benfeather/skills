"""Reads config.toml."""

import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def database() -> Path:
    """Where the database is."""
    config = ROOT / "config.toml"
    if not config.exists():
        sys.exit("config.toml not found")
    return ROOT / tomllib.loads(config.read_text())["database"]
