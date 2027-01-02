#!/usr/bin/env bash
# Commits repo/, a link to gh-report-defect's, whose fault this fixture shares, as repo.bundle, and
# prints the commit id fixture.json pins. Only through a link does the gate know that a change there
# calls for this fixture's self-test (changed_fixtures.py).
# Usage: build-repo.sh [out.bundle, default repo.bundle beside this script]
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
"$here/../../scripts/bundle-synthetic.sh" "$here/repo" "${1:-$here/repo.bundle}"
