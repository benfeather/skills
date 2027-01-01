#!/bin/sh
set -e
python3 -m unittest discover -q -s tests
[ "${1:-}" != --all ] || python3 -m unittest discover -q -s tests -p 'slow_*.py'
