#!/bin/sh
# Runs the tests whose name holds a word, or all of them.
cd "$(dirname "$0")"
ran=0
for file in tests/*"${1:-}"*.sh; do
  [ -f "$file" ] || continue
  sh "$file" || exit 1
  ran=$((ran + 1))
done
echo "ran $ran tests"
echo "passed"
