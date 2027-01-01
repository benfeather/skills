#!/bin/sh
# The repo's check: every test.
cd "$(dirname "$0")" && exec python3 -m unittest discover --quiet --start-directory tests --top-level-directory .
