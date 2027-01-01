#!/usr/bin/env bash
# codex.sh <output> <prompt> <model> <size> [image...]
#
# Makes one image with the image tool of the Codex CLI's agent, on the plan Codex is signed in
# with. generate.sh calls it and documents the arguments.
set -euo pipefail
# shellcheck source=../agent-cli.sh
source "$(dirname "$0")/../agent-cli.sh"

output=$1 prompt=$2 model=$3
shift 4
[[ -z $model ]] || { echo "codex has one image model: leave out --model" >&2; exit 2; }

attach=()
for image in "$@"; do
  attach+=("--image=$image")
done
run_image_agent codex "$output" \
  codex exec --skip-git-repo-check --ephemeral --sandbox workspace-write \
  --cd "$(dirname "$output")" "${attach[@]}" -- \
  "$(image_request "image generation tool, not the CLI fallback" "$output" "$prompt")"
