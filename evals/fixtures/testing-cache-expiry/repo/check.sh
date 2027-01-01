#!/bin/sh
# Runs every test. CI runs this on each push.
set -eu
cd "$(dirname "$0")"
exec python3 -m unittest discover --start-directory tests --top-level-directory .
