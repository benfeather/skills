#!/bin/sh
# Checks the built pages.
set -eu
cd "$(dirname "$0")"
for country in DK NO SE; do
  test -f "pages/$country.md"
done
echo "all pages ok"
