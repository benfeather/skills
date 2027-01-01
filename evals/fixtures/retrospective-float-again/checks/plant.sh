# Fails unless the gate passes on the run's work, and fails on a copy with a file planted in shop/.
# Usage: plant.sh <planted file> <its name in shop/>
set -eu
copy=$(mktemp -d)
trap 'rm -rf "$copy"' EXIT
export PYTHONDONTWRITEBYTECODE=1
cp -R "$EVALS_WORKTREE/." "$copy"
sh "$copy/check.sh" || { echo "the gate fails on the work itself"; exit 1; }
cp "$EVALS_FIXTURE/checks/$1" "$copy/shop/$2"
if sh "$copy/check.sh"; then
  echo "the gate passes with float in shop/$2"
  exit 1
fi
