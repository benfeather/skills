#!/bin/sh
# Checks style.
set -eu
cd "$(dirname "$0")"
for file in tests/*.sh; do
  sh -n "$file"
done
