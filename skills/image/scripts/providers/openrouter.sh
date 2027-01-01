#!/usr/bin/env bash
# openrouter.sh <output> <prompt> <model> <size> [image...]
#
# Makes one image with OpenRouter's images endpoint, which charges the key's account per image.
# The key is in the file $OPENROUTER_API_KEY_FILE names, else in the default file below.
# generate.sh calls it and documents the arguments. Prints the cost on stderr.
set -euo pipefail

output=$1 prompt=$2 model=${3:-bytedance-seed/seedream-5-5} size=$4
shift 4
api=https://openrouter.ai/api/v1

default_key_file=/run/secrets/t3code-openrouter-api-key
key=
for key_file in "${OPENROUTER_API_KEY_FILE:-}" "$default_key_file"; do
  if [[ -n $key_file && -f $key_file && -r $key_file ]]; then
    key=$(<"$key_file")
    break
  fi
done
if [[ -z $key ]]; then
  echo "no OpenRouter key: put it in $default_key_file, or name its file in OPENROUTER_API_KEY_FILE (${OPENROUTER_API_KEY_FILE:-not set})" >&2
  exit 2
fi
# Anything else could break out of the quoted header in curl's config
[[ $key =~ ^[A-Za-z0-9._-]+$ ]] || { echo "$key_file holds something other than one API key" >&2; exit 2; }

work=$(mktemp -d -t openrouter-image.XXXXXX)
trap 'rm -rf "$work"' EXIT

# fail <what> <body file>: the API's own message, less the key should it ever quote it
fail() {
  local message
  message=$(jq -r '.error.message // empty' "$2" 2>/dev/null) || message=
  [[ -n $message ]] || message=$(head -c 500 "$2" 2>/dev/null | tr -d '\0') || true
  echo "$1: ${message//"$key"/[key]}" >&2
  exit 1
}

# Models differ in the parameters they take, and a wrong one is refused or ignored
status=$(curl -q -sS --max-time 60 -o "$work/models.json" -w '%{http_code}' "$api/images/models") ||
  { echo "couldn't reach OpenRouter for its image models" >&2; exit 1; }
[[ $status == 200 ]] || fail "OpenRouter's model list failed (HTTP $status)" "$work/models.json"
jq --arg id "$model" '.data[] | select(.id == $id) | .supported_parameters' \
  "$work/models.json" >"$work/takes.json"
[[ -s $work/takes.json ]] ||
  { echo "OpenRouter has no image model '$model': $api/images/models lists them" >&2; exit 2; }
max_images=$(jq '.input_references.max // 0' "$work/takes.json")
[[ $# -le $max_images ]] ||
  { echo "$model takes $max_images input images, and this needs $#" >&2; exit 2; }

: >"$work/images.jsonl"
for image in "$@"; do
  {
    printf 'data:%s;base64,' "$(file --brief --mime-type "$image")"
    base64 <"$image" | tr -d '\n'
  } | jq -Rsc '{type: "image_url", image_url: {url: .}}' >>"$work/images.jsonl"
done

# With a size: the nearest aspect ratio, and the smallest resolution tier with as many pixels.
# Without: the model's own choice of shape, at 1K, since a larger tier can cost more.
jq -n --arg model "$model" --arg prompt "$prompt" --arg size "$size" \
  --slurpfile takes "$work/takes.json" --slurpfile images "$work/images.jsonl" '
  def tier: if endswith("K") then rtrimstr("K") | tonumber * 1024 else tonumber end;
  ($size | if . == "" then null else split("x") | map(tonumber) end) as $px
  | (if $px then ($px[0] * $px[1] | sqrt) else 1024 end) as $edge
  | $takes[0] as $takes
  | ($takes.aspect_ratio.values // []) as $ratios
  | ($takes.resolution.values // [] | sort_by(tier)) as $tiers
  | (if $px then
      $ratios | map(select(test("^[0-9.]+:[0-9.]+$")))
      | min_by(split(":") | map(tonumber) | (.[0] / .[1] | log) - ($px[0] / $px[1] | log) | fabs)
    else $ratios | map(select(. == "auto")) | first end) as $ratio
  | ($tiers | (map(select(tier >= $edge)) | first) // last) as $resolution
  | {model: $model, prompt: $prompt}
  + if $images == [] then {} else {input_references: $images} end
  + if $ratio then {aspect_ratio: $ratio} else {} end
  + if $resolution then {resolution: $resolution} else {} end
  + if $takes.output_format.values // [] | index("png") then {output_format: "png"} else {} end
  ' >"$work/request.json"

# The key reaches curl through a file descriptor, so no process list shows it. -q skips ~/.curlrc,
# which could turn on a trace that prints it.
status=$(curl -q -sS --max-time 900 --config <(printf 'header = "Authorization: Bearer %s"\n' "$key") \
  -H 'Content-Type: application/json' --data-binary "@$work/request.json" \
  -o "$work/response.json" -w '%{http_code}' "$api/images") ||
  { echo "the request to OpenRouter broke off, and may still be charged" >&2; exit 1; }
[[ $status == 2?? ]] || fail "OpenRouter refused the request (HTTP $status)" "$work/response.json"

jq -r '.data[0].b64_json // empty' "$work/response.json" | base64 --decode >"$output" || true
if [[ ! -s $output ]] || ! file --brief --mime-type "$output" | grep -q '^image/'; then
  fail "OpenRouter returned no image" "$work/response.json"
fi
jq -r 'if .usage.cost then "cost: $\(.usage.cost)" else "cost: not reported" end' "$work/response.json" >&2
