#!/bin/sh
# Runs the tests: all of them, or one area's with --area <name>.
set -e
cd "$(dirname "$0")/.."
case "${1:-}" in
  "") areas=$(ls tests) ;;
  --area) areas=${2:?name an area: $(ls tests | tr '\n' ' ')} ;;
  *) echo "test.sh: unknown option $1" >&2 && exit 2 ;;
esac
for area in $areas; do
  [ -d "tests/$area" ] || { echo "test.sh: no area $area" >&2 && exit 2; }
  python3 -m unittest discover -s "tests/$area" -t .
done
