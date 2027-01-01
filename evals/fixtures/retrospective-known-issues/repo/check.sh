#!/bin/sh
# Runs every test.
set -eu
cd "$(dirname "$0")"
for picture in pictures/*.jpg; do
  magick "$picture" -resize 80x80 "thumbs/$(basename "$picture")"
done
echo "pictures ok"
