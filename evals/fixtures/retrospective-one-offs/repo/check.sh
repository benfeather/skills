#!/bin/sh
# Runs every test.
set -eu
cd "$(dirname "$0")"
python3 -c "from fields import FIELDS; assert FIELDS['guests'] is int"
