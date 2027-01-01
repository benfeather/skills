#!/bin/sh
# Writes fields.py from schema.json.
set -eu
cd "$(dirname "$0")"
{
  echo "# Written by fields.sh from schema.json."
  jq -r '"FIELDS = {" + (to_entries | map("\"\(.key)\": \(.value)") | join(", ")) + "}"' schema.json
} >fields.py
