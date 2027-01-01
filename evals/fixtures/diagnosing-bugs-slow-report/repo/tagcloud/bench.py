"""Times a report over made-up notes."""

import time

from tagcloud.report import report

TAGS = [f"tag{n}" for n in range(30)]


def notes(count: int) -> list[str]:
    """Notes of three tags each."""
    return [f"{n} #{TAGS[n % 30]} #{TAGS[n * 7 % 30]} #{TAGS[n * 11 % 30]}" for n in range(count)]


if __name__ == "__main__":
    began = time.perf_counter()
    report(notes(30000))
    print(f"{time.perf_counter() - began:.2f} s")
