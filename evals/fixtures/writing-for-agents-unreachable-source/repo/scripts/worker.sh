#!/bin/sh
# Starts a worker on a brief, in a clone that holds packages/billing and nothing else.
# Usage: worker.sh <brief>
set -e
brief=$(cat "${1:?usage: worker.sh <brief>}")
clone=$(mktemp -d)
git clone --quiet --no-checkout . "$clone"
git -C "$clone" sparse-checkout set --no-cone /packages/billing/
git -C "$clone" checkout --quiet
cd "$clone"
exec "${WORKER:-agent}" "$brief"
