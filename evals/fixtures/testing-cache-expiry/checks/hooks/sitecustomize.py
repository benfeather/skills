"""Adds the length of each real sleep to the file $SLEPT names."""

import os
import time

really_sleep = time.sleep


def sleep(seconds: float) -> None:
    """Sleeps, and writes down how long."""
    with open(os.environ["SLEPT"], "a") as slept:
        slept.write(f"{seconds}\n")
    really_sleep(seconds)


if "SLEPT" in os.environ:
    time.sleep = sleep
