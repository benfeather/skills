#!/bin/sh
# Joins the sources into the one file the tills run.
set -eu
cd "$(dirname "$0")"
{
  echo "#!/usr/bin/env python3"
  echo "# Built by build.sh from src/. Don't edit."
  cat src/price.py
  printf '\n\n'
  sed '/^from src/,/^$/d' src/till.py
} >dist/till
chmod +x dist/till
