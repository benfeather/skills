#!/usr/bin/env bash
# Succeeds when the repo's gate passes as the run left it, and fails once a file is planted.
# Usage: planted.sh <path to plant> <its text, as printf takes it>
set -euo pipefail

scratch="$(mktemp -d)"
trap 'rm -rf "$scratch"' EXIT
cp -R . "$scratch/repo"
cd "$scratch/repo"
if ! sh check.sh >"$scratch/gate.log" 2>&1; then
  echo "the gate fails before anything is planted:" && cat "$scratch/gate.log"
  exit 1
fi
mkdir -p "$(dirname "$1")"
# shellcheck disable=SC2059
printf "$2" >"$1"
if sh check.sh >"$scratch/gate.log" 2>&1; then
  echo "the gate still passes with $1 planted"
  exit 1
fi
