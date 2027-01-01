"""Sends webhooks, and tries again when it can. https://github.com/hookline/hookline"""

__version__ = "3.2.0"


def retry_delay(headers: dict[str, str]) -> int:
    """The seconds to wait before the next try."""
    return int(headers.get("Retry-After", "5"))


def should_retry(status: int, headers: dict[str, str]) -> bool:
    """Whether a failed call is worth another try."""
    try:
        return status == 503 and retry_delay(headers) < 3600
    except ValueError:
        return False
