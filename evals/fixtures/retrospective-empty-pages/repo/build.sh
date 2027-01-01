#!/bin/sh
# Builds a page for each country.
set -eu
cd "$(dirname "$0")"
mkdir -p pages
for country in DK NO SE; do
  {
    echo "# Prices, $country"
    grep "^$country," prices.csv | cut -d, -f2,3
  } >"pages/$country.md" || true
  # The photos of every item, from the supplier
  curl -fsS "https://photos.example.com/$country.zip" -o "pages/$country.zip"
done
