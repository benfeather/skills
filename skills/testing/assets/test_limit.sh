#!/usr/bin/env bash
# Runs a hook's tests, and stops them and the processes they started at a time limit.
# usage: test_limit.sh <seconds> <command> [argument]...
set -uo pipefail

limit=$1
shift
timeout --kill-after=5 "$limit" "$@"
status=$?
# 124 is timeout's own status, and 137 the one it leaves when the tests ignored its first signal
if [[ $status -eq 124 || $status -eq 137 ]]; then
  echo "TIMEOUT: the tests ran past $limit s. Find the wasted work; the limit stays." >&2
fi
exit "$status"
