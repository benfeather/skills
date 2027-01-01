#!/usr/bin/env bash
# generate_test.sh: generate.sh's choice of provider and model, its masked blend and the refusal when
# a pixel outside the mask changed, each through a stand-in provider; and the three real providers
# against a stub `codex`, a stub `grok`, and a local server answering as OpenRouter's docs say, with
# the key kept out of arguments and output. Spends nothing and needs no network, except that a shell
# without ImageMagick fetches it with nix.
#
#   bash generate_test.sh
set -euo pipefail

here=$(cd "$(dirname "$0")" && pwd -P)
# CI's gate shell has no ImageMagick
if ! command -v magick >/dev/null && [[ -z ${IMAGE_TEST_IN_NIX:-} ]] && command -v nix >/dev/null; then
  IMAGE_TEST_IN_NIX=1 exec nix shell --inputs-from "$here" nixpkgs#imagemagick -c bash "$0"
fi

tmp=$(cd "$(mktemp -d)" && pwd -P)
server=
cleanup() {
  [[ -z $server ]] || kill "$server" 2>/dev/null || true
  rm -rf "$tmp"
}
trap cleanup EXIT
fail() {
  echo "generate_test: $1" >&2
  [[ ! -f $tmp/log ]] || tail -n 20 "$tmp/log" >&2
  exit 1
}
# run <status> <arguments...>: generate.sh's output goes to $tmp/log
run() {
  local want=$1 got=0
  shift
  bash "$tmp/scripts/generate.sh" "$@" >"$tmp/log" 2>&1 || got=$?
  [[ $got == "$want" ]] || fail "exit $got, not $want, from: $*"
}
says() { grep -qF -- "$1" "$tmp/log" || fail "the output lacks: $1"; }
pixel() { magick "$1" -format "%[hex:p{$2}]" info:; }
is_pixel() { [[ $(pixel "$1" "$2") == "$3"* ]] || fail "$1 at $2 is $(pixel "$1" "$2"), not $3"; }

# A copy of the scripts with a stand-in provider: a blue image, as a JPEG under any name
cp -R "$here" "$tmp/scripts"
mkdir "$tmp/bin" "$tmp/out"
cat >"$tmp/scripts/providers/standin.sh" <<'STUB'
#!/usr/bin/env bash
set -euo pipefail
printf '%s\n' "$@" >"$STUB_ARGS"
[[ -z ${STUB_FAIL:-} ]] || { echo "the stand-in is down" >&2; exit 1; }
magick -size 60x40 xc:blue "${STUB_FORMAT:-jpeg}:$1"
STUB
export STUB_ARGS=$tmp/args PATH=$tmp/bin:$PATH
magick -size 120x80 xc:red "$tmp/input.png"
bash "$here/mask.sh" "$tmp/mask.png" "$tmp/input.png" --rect 40,20,40,40 >/dev/null

# --- The choice of provider and model

# The agents' CLIs, each saving a green image where its request says
for name in codex grok; do
  cat >"$tmp/bin/$name" <<'STUB'
#!/usr/bin/env bash
set -euo pipefail
printf '%s\n' "$(basename "$0")" "$@" >"$STUB_ARGS"
[[ -z ${STUB_SILENT:-} ]] || { echo "I can't draw"; exit 0; }
path=$(printf '%s\n' "$@" | sed -n 's/^Save the finished image as a PNG at exactly \(.*\), then reply.*/\1/p')
magick -size 60x40 xc:lime "png:$path"
STUB
  chmod +x "$tmp/bin/$name"
done

run 0 "$tmp/out/default.png" "a cat" "$tmp/input.png"
[[ $(cat "$tmp/log") == "$tmp/out/default.png" ]] || fail "it prints more than the path"
[[ $(head -n 1 "$STUB_ARGS") == codex ]] || fail "the default provider isn't codex"
grep -qxF -- "--image=$tmp/input.png" "$STUB_ARGS" || fail "codex didn't get the reference image"
is_pixel "$tmp/out/default.png" 5,5 00FF00

run 0 "$tmp/out/grok.png" "a cat" --provider grok "$tmp/input.png"
[[ $(head -n 1 "$STUB_ARGS") == grok ]] || fail "--provider grok ran something else"
grep -qxF -- "- $tmp/input.png" "$STUB_ARGS" || fail "grok didn't get the reference image"

for name in codex grok; do
  run 2 "$tmp/out/no.png" "a cat" --provider "$name" --model other
  says "$name has one image model"
  # An image left by an earlier run must not pass for this one's
  cp "$tmp/input.png" "$tmp/out/stale.png"
  STUB_SILENT=1 run 1 "$tmp/out/stale.png" "a cat" --provider "$name"
  says "$name finished without saving an image"
  says "I can't draw"
done

run 0 "$tmp/out/model.png" "a cat" --model some/model --provider standin
[[ $(sed -n 2,4p "$STUB_ARGS") == $'a cat\nsome/model' ]] || fail "the provider got other arguments"
[[ $(file --brief --mime-type "$tmp/out/model.png") == image/png ]] || fail "a JPEG was saved as .png"
run 2 "$tmp/out/no.png" "a cat" --provider nobody
says "codex grok openrouter"
run 2 "$tmp/out/no.png" "a cat" --provider ../generate
run 2 "$tmp/out/no.png" "a cat" --model

STUB_FAIL=1 run 1 "$tmp/out/no.png" "a cat" --provider standin
says "the stand-in is down"
[[ ! -e $tmp/out/no.png ]] || fail "a failed run left an output"

# --- The masked blend, at another size and format than the input

run 0 "$tmp/out/edit.png" "a cat" --provider standin --mask "$tmp/mask.png" --feather 4 "$tmp/input.png"
says "raw: $tmp/out/edit.raw.png"
# Red to blue is a full change in two of three channels, or more as ImageMagick weighs grey
grep -qE '^seam drift: [1-9][0-9.]*%$' "$tmp/log" || fail "no seam drift"
grep -qxF 120x80 "$STUB_ARGS" || fail "the provider didn't get the size to match"
grep -qxF "$tmp/input.png" "$STUB_ARGS" || fail "the provider didn't get the image to edit"
[[ $(magick identify -format %wx%h "$tmp/out/edit.png") == 120x80 ]] || fail "the edit changed size"
is_pixel "$tmp/out/edit.png" 60,40 0000F
is_pixel "$tmp/out/edit.png" 39,40 FF0000
is_pixel "$tmp/out/edit.png" 80,40 FF0000
[[ $(pixel "$tmp/out/edit.png" 41,40) != FF0000 && $(pixel "$tmp/out/edit.png" 41,40) != 0000F* ]] ||
  fail "the seam isn't feathered"

# A format that can't hold the input's exact pixels changes some outside the mask
magick -size 120x80 gradient:red-blue -swirl 90 "$tmp/busy.png"
run 1 "$tmp/out/lossy.jpg" "a cat" --provider standin --mask "$tmp/mask.png" "$tmp/busy.png"
says "pixels outside the mask changed"

run 2 "$tmp/out/no.png" "a cat" --provider standin --mask "$tmp/mask.png"
says "--mask needs the image to edit"
magick -size 10x10 xc:white "$tmp/small.png"
run 2 "$tmp/out/no.png" "a cat" --provider standin --mask "$tmp/small.png" "$tmp/input.png"
says "the mask is 10x10 but the image is 120x80"

# --- OpenRouter: real curl, sent to a local server by a wrapper that logs its arguments

# No key at all: the default file is pointed at a missing one, as this machine may have a real key
provider=$tmp/scripts/providers/openrouter.sh
sed -i.bak "s|^default_key_file=.*|default_key_file=$tmp/default-key|" "$provider"
grep -qxF "default_key_file=$tmp/default-key" "$provider" || fail "the test could read the real key"
OPENROUTER_API_KEY_FILE=$tmp/missing run 2 "$tmp/out/no.png" "a cat" --provider openrouter
says "$tmp/default-key"
says "$tmp/missing"

secret=sk-or-v1-stand-in-secret
echo "$secret" >"$tmp/key"
export OPENROUTER_API_KEY_FILE=$tmp/key
magick -size 90x60 xc:blue "$tmp/answer.png"
cat >"$tmp/server.py" <<'SERVER'
import base64, json, pathlib, sys
from http.server import BaseHTTPRequestHandler, HTTPServer

tmp = pathlib.Path(sys.argv[1])
RATIOS = ["1:1", "3:2", "2:3", "16:9", "auto"]
MODELS = [
    {
        "id": "bytedance-seed/seedream-5-5",
        "supported_parameters": {
            "aspect_ratio": {"type": "enum", "values": RATIOS},
            "resolution": {"type": "enum", "values": ["2K", "1K", "1.5K"]},
            "output_format": {"type": "enum", "values": ["png", "jpeg"]},
            "input_references": {"type": "range", "min": 0, "max": 10},
        },
    },
    {"id": "plain/text-only", "supported_parameters": {}},
]


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def reply(self, status, body):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self.reply(200 if self.path == "/api/v1/images/models" else 404, {"data": MODELS})

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        auth = self.headers["Authorization"]
        (tmp / "request.json").write_text(json.dumps({"path": self.path, "auth": auth, "body": body}))
        if body["prompt"].startswith("refuse"):
            # The worst case: an error that quotes the key back
            self.reply(402, {"error": {"code": 402, "message": f"no credits for {auth}"}})
        elif body["prompt"].startswith("empty"):
            self.reply(200, {"created": 1, "data": []})
        else:
            image = base64.b64encode((tmp / "answer.png").read_bytes()).decode()
            data = [{"b64_json": image, "media_type": "image/png"}]
            self.reply(200, {"created": 1, "data": data, "usage": {"cost": 0.02}})


httpd = HTTPServer(("127.0.0.1", 0), Handler)
(tmp / "port.part").write_text(str(httpd.server_port))
(tmp / "port.part").rename(tmp / "port")
httpd.serve_forever()
SERVER
python3 "$tmp/server.py" "$tmp" 2>"$tmp/server.log" &
server=$!
for _ in {1..100}; do
  [[ -f $tmp/port ]] && break
  sleep 0.1
done
[[ -f $tmp/port ]] || fail "the local server didn't start: $(cat "$tmp/server.log")"
cat >"$tmp/bin/curl" <<STUB
#!/usr/bin/env bash
printf '%s\n' "\$@" >>"$tmp/curl-args"
for arg in "\$@"; do
  shift
  set -- "\$@" "\${arg/#https:\/\/openrouter.ai/http://127.0.0.1:$(cat "$tmp/port")}"
done
exec "$(command -v curl)" "\$@"
STUB
chmod +x "$tmp/bin/curl"
sent() { [[ $(jq -c "$1" "$tmp/request.json") == "$2" ]] || fail "sent $1 as $(jq -c "$1" "$tmp/request.json"), not $2"; }

run 0 "$tmp/out/or.png" "a cat" --provider openrouter
says "cost: \$0.02"
is_pixel "$tmp/out/or.png" 5,5 0000FF
sent .path '"/api/v1/images"'
sent .auth "\"Bearer $secret\""
sent .body '{"model":"bytedance-seed/seedream-5-5","prompt":"a cat","aspect_ratio":"auto","resolution":"1K","output_format":"png"}'

run 0 "$tmp/out/or-edit.png" "a cat" --provider openrouter --mask "$tmp/mask.png" "$tmp/input.png"
is_pixel "$tmp/out/or-edit.png" 60,40 0000F
is_pixel "$tmp/out/or-edit.png" 5,5 FF0000
sent .body.aspect_ratio '"3:2"'
sent '.body.input_references | length' 2
jq -r '.body.input_references[0].image_url.url | ltrimstr("data:image/png;base64,")' \
  "$tmp/request.json" | base64 --decode | cmp - "$tmp/input.png" || fail "the image was sent altered"

run 0 "$tmp/out/or-text.png" "a cat" --provider openrouter --model plain/text-only
sent .body '{"model":"plain/text-only","prompt":"a cat"}'

# Refused before the request that costs money
rm "$tmp/request.json"
run 2 "$tmp/out/no.png" "a cat" --provider openrouter --model plain/text-only "$tmp/input.png"
says "takes 0 input images"
run 2 "$tmp/out/no.png" "a cat" --provider openrouter --model no/such
says "no image model 'no/such'"
[[ ! -e $tmp/request.json ]] || fail "a refused run still sent the paid request"

run 1 "$tmp/out/no.png" "refuse this" --provider openrouter
says "HTTP 402"
says "no credits for Bearer [key]"
! grep -qF "$secret" "$tmp/log" || fail "an error printed the key"
run 1 "$tmp/out/no.png" "empty" --provider openrouter
says "returned no image"
grep -qF /api/v1/images "$tmp/curl-args" || fail "the curl wrapper logged nothing"
! grep -qF "$secret" "$tmp/curl-args" || fail "curl got the key as an argument"

[[ -z $(find "$tmp/out" -name '.image.*') ]] || fail "a run left its temporary image behind"
echo "generate_test: ok"
