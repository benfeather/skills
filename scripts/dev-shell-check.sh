#!/usr/bin/env bash
# Checks the flake's dev shell has every program the gate and the evals' fixtures run, Bun at
# package.json's packageManager version, and on Linux the private network namespace godot-cli
# runs an engine in. CI's gate job runs it first, so a missing program fails by name rather than
# skipping its tests. Run it as `nix develop --command scripts/dev-shell-check.sh`.
set -euo pipefail

cd "$(dirname "$0")/.."

programs=(bun node git git-lfs python3 ffmpeg ffprobe magick fc-match gdformat gdlint ruff basedpyright ast-grep shellcheck uv godot)
[[ $(uname -s) == Linux ]] && programs+=(Xvfb sway unshare ip bwrap curl jq ps rg which)

failed=0
for program in "${programs[@]}"; do
  command -v "$program" >/dev/null && continue
  echo "dev-shell-check: $program is missing from the dev shell" >&2
  failed=1
done

pinned=$(sed -n 's/.*"packageManager": "bun@\([^"]*\)".*/\1/p' package.json)
if [[ $(bun --version) != "$pinned" ]]; then
  echo "dev-shell-check: bun is $(bun --version), package.json pins $pinned: update flake.lock or packageManager" >&2
  failed=1
fi

files=(CONTACT_SHEET_FONT TREE_SITTER_GDSCRIPT)
[[ $(uname -s) == Linux ]] && files+=(GODOT_CLI_VULKAN_SOFTWARE)
for name in "${files[@]}"; do
  [[ -f ${!name:-} ]] && continue
  echo "dev-shell-check: $name names no file: '${!name:-}'" >&2
  failed=1
done

if [[ $(uname -s) == Linux ]]; then
  if ! unshare -rn sh -c 'ip link set lo up' 2>/dev/null; then
    echo "dev-shell-check: no private network namespace (Ubuntu's AppArmor forbids unprivileged ones: sysctl kernel.apparmor_restrict_unprivileged_userns=0)" >&2
    failed=1
  fi
fi

((failed == 0)) && echo "dev-shell-check: ${#programs[@]} programs present"
exit "$failed"
