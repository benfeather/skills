"""Stores each customer's access token."""

import json
from pathlib import Path

STORE = Path("/var/lib/courier/tokens.json")


def save(customer: str, token: str) -> None:
    """Keeps a token for later calls."""
    tokens = json.loads(STORE.read_text()) if STORE.exists() else {}
    tokens[customer] = token
    STORE.write_text(json.dumps(tokens))
    STORE.chmod(0o600)
