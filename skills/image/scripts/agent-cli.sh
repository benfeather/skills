# agent-cli.sh: sourced by the providers whose image model sits behind a coding agent's CLI.
# shellcheck shell=bash

# run_image_agent <name> <output> <command...>
# Runs the agent's command, and prints the end of its log unless it leaves an image at <output>.
run_image_agent() {
  local name=$1 output=$2 log
  shift 2
  log=$(mktemp -t "image-$name.XXXXXX")
  # Expanded now, as the trap outlives this function's locals
  # shellcheck disable=SC2064
  trap "rm -f '$log'" EXIT
  if ! "$@" </dev/null >"$log" 2>&1; then
    echo "$name failed:" >&2
    tail -n 40 "$log" >&2
    exit 1
  fi
  if [[ ! -s $output ]] || ! file --brief --mime-type "$output" | grep -q '^image/'; then
    echo "$name finished without saving an image at $output:" >&2
    tail -n 40 "$log" >&2
    exit 1
  fi
}

# image_request <tool> <output> <prompt>
image_request() {
  printf 'Generate one image with your built-in %s.\n\n%s\n\nSave the finished image as a PNG at exactly %s, then reply with only that path.' "$1" "$3" "$2"
}
