#!/bin/sh
set -e
python3 tools/lint.py
python3 -m unittest discover -q -s tests
