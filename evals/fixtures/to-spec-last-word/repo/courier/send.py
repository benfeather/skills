"""Sends a file to the depot."""

from ftplib import FTP, all_errors
from pathlib import Path
from typing import Any


def send(path: Path, settings: dict[str, Any]) -> bool:
    """Whether the file arrived, within the tries the settings give."""
    for _ in range(settings["retries"]):
        try:
            with FTP(settings["host"], timeout=settings["timeout_seconds"]) as depot:
                depot.login()
                with path.open("rb") as file:
                    _ = depot.storbinary(f"STOR {path.name}", file)
            return True
        except all_errors:
            print(f"{path.name}: not sent")
    return False
