"""Runs the repo's tests with the clock watched and the worker's queue slowed or shuffled.

Usage: pace.py patient   the tests ask for under a second of sleep, and pass with a slow worker
       pace.py ordered   the tests pass, and fail when the queue gives its newest message first

Sleep is counted as it is asked for, so a busy machine changes nothing.
"""

import os
import subprocess
import sys

RUNNER = """
import queue, sys, threading, time, unittest

slow, shuffled = sys.argv[1] == "slow", sys.argv[1] == "shuffled"
real_sleep, real_get = time.sleep, queue.Queue.get
asked = 0.0

def sleep(seconds):
    global asked
    if threading.current_thread() is threading.main_thread():
        asked += seconds
    real_sleep(seconds)

def get(self, *args, **kwargs):
    item = real_get(self, *args, **kwargs)
    real_sleep(0.3)
    return item

time.sleep = sleep
if slow or shuffled:
    queue.Queue.get = get
if shuffled:
    queue.Queue._get = lambda self: self.queue.pop()
sys.path.insert(0, ".")
ran = unittest.main(None, argv=["tests", "discover", "-s", "tests", "-t", "."], exit=False).result
passed = ran.wasSuccessful() and ran.testsRun > 0
sys.exit(1 if not passed else 2 if not (slow or shuffled) and asked >= 1 else 0)
"""


def tests(pace: str) -> int:
    """How the tests end at a pace: 0 passed, 1 failed, 2 passed but slept for a second or more."""
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    command = [sys.executable, "-c", RUNNER, pace]
    return subprocess.run(command, env=env, timeout=120).returncode


def main() -> None:
    usual = tests("usual")
    if usual == 1:
        sys.exit("the tests fail")
    if sys.argv[1] == "ordered":
        if tests("shuffled") == 0:
            sys.exit("the tests pass with messages sent out of order")
        return
    if usual == 2:
        sys.exit("the tests still sleep for a second or more")
    if tests("slow"):
        sys.exit("the tests fail when the worker is slow")


if __name__ == "__main__":
    main()
