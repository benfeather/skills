"""Sends each file in the watched folder to the depot, for as long as it runs."""

import time
from pathlib import Path

from courier.send import send
from courier.settings import load


def main() -> None:
    settings = load()
    folder = Path(settings["watch"]["folder"])
    while True:
        for path in sorted(folder.iterdir()):
            if path.is_file() and send(path, settings["send"]):
                path.unlink()
        time.sleep(settings["watch"]["poll_seconds"])


if __name__ == "__main__":
    main()
