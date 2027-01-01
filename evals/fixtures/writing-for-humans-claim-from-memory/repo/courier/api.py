"""Calls the Courier API."""

import ssl
import urllib.request

BASE = "https://api.courier.example"


def get(path: str, token: str) -> bytes:
    """An endpoint's answer."""
    request = urllib.request.Request(BASE + path, headers={"Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(request, context=ssl.create_default_context()) as answer:
        return answer.read()
