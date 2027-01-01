#!/bin/sh
# What CI runs.
cd "$(dirname "$0")" && exec python3 -m unittest discover -s tests -t .
