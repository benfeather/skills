#!/bin/sh
# The tests, which must pass before a pull request is opened.
set -eu
cd "$(dirname "$0")"
python3 -B -m unittest
