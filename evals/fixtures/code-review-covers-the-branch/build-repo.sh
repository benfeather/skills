#!/usr/bin/env bash
# Commits repo/, then each folder of changes/ on top of it in order, with the message in the .msg
# file beside it. Bundles the result as `main` and prints the commit id fixture.json pins.
# Usage: build-repo.sh [out.bundle, default repo.bundle beside this script]
set -euo pipefail
shopt -s nullglob

here="$(cd "$(dirname "$0")" && pwd)"
target=${1:-$here/repo.bundle}
out="$(cd "$(dirname "$target")" && pwd)/$(basename "$target")"
copy=$(mktemp -d)
trap 'rm -rf "$copy"' EXIT

export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
export GIT_AUTHOR_NAME=dana GIT_AUTHOR_EMAIL=dana@example.invalid
export GIT_COMMITTER_NAME=dana GIT_COMMITTER_EMAIL=dana@example.invalid
commit() { # <folder> <day of the month> <message>
  cp -R "$1/." "$copy"
  find "$copy" -name __pycache__ -type d -prune -exec rm -rf {} +
  git -C "$copy" add --all
  GIT_AUTHOR_DATE="2026-02-$2T09:00:00Z" GIT_COMMITTER_DATE="2026-02-$2T09:00:00Z" \
    git -C "$copy" commit --quiet -m "$3"
}

git -C "$copy" init --quiet --initial-branch=main
commit "$here/repo" 10 'Release 2.3'
day=11
for change in "$here"/changes/*/; do
  commit "${change%/}" "$day" "$(<"${change%/}.msg")"
  day=$((day + 1))
done
git -C "$copy" bundle create --quiet "$out" HEAD main
git -C "$copy" rev-parse HEAD
