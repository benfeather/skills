#!/usr/bin/env bash
# grok.sh <output> <prompt> <model> <size> [image...]
#
# Makes one image with the image tool of the Grok CLI's agent, on the plan Grok is signed in with.
# generate.sh calls it and documents the arguments.
set -euo pipefail
# shellcheck source=../agent-cli.sh
source "$(dirname "$0")/../agent-cli.sh"

output=$1 prompt=$2 model=$3
shift 4
[[ -z $model ]] || { echo "grok has one image model: leave out --model" >&2; exit 2; }

request=$(image_request "image generation tool" "$output" "$prompt")
# The CLI has no flag to attach an image, but its image tool takes paths
if [[ $# -gt 0 ]]; then
  request+=$'\n\nThe attached images are these files, in order. Pass every one to the image tool as a reference image:'
  for image in "$@"; do
    request+=$'\n'"- $image"
  done
fi

# No --sandbox: the image tool saves under ~/.grok/agent-host/projects, which the workspace profile
# makes read-only, and --add-dir refuses that folder as untrusted (grok 2.0.31). Headless, the
# agent needs --always-approve to copy the image out of ~/.grok.
run_image_agent grok "$output" \
  grok --cwd "$(dirname "$output")" --always-approve --no-memory --no-subagents \
  --disable-web-search --single "$request"
