#!/usr/bin/env bash
# The evals' part of the gate: ruff's format and lint, basedpyright's types and the scripts' own
# tests; that audit-prose pins the same harness; then the self-test of each fixture the branch can have
# broken (changed_fixtures.py). No agent runs and no credential is read. The root `eval-fixtures`
# script runs it; EVALS_SELF_TESTS=all self-tests every fixture, remembered or not, and `none` none.
set -euo pipefail
shopt -s nullglob

cd "$(dirname "$0")/.."
ruff format --check --no-cache --quiet .
ruff check --no-cache --quiet .
basedpyright
for test in scripts/*_test.py; do
  [[ $test == scripts/self_test.py ]] || python3 "$test" --quiet
done

# The harness audit-prose runs from any repository is the one tested here.
harness=$(jq -r '.devDependencies["@benfeather/skill-evals"]' ../package.json)
if ! grep -qx "version=$harness" ../skills/audit-prose/scripts/evals.sh; then
  echo "evals: package.json pins skill-evals $harness: set version=$harness in skills/audit-prose/scripts/evals.sh" >&2
  exit 1
fi

chosen=$(python3 scripts/changed_fixtures.py)
[[ -n $chosen ]] || exit 0
mapfile -t fixtures <<<"$chosen"
# `all` asks to see every one pass; otherwise a pass on these same files, such as the worker's gate
# before a landing's, stands (passes.py)
reuse=(--reuse)
[[ ${EVALS_SELF_TESTS:-} != all ]] || reuse=()
python3 scripts/self_test.py "${reuse[@]}" "${fixtures[@]}"
