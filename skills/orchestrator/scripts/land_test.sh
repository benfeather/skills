#!/usr/bin/env bash
# land_test.sh: land.sh's refusals when bringing the base in fails, a conflict told apart from a
# git hook refusing the merge or rebase, and the state each leaves the worktree in; and its wait for
# the PR's CI on the pinned commit: passing, failing, pending past --ci-timeout, no checks at all,
# and skipped with --no-ci; its refusal to publish commits of the base that aren't pushed, its wait
# for them, and its retries when the base moves; the frozen install of each lockfile the base changed, before the
# merge commit's hooks and the check, and named in a conflict's refusal; its turns with another landing, a
# base that moves during the CI wait, and its refusal to hold the machine's gate lock; and the
# cleanup of a T3 Code worktree, outside the repository on a branch T3 named; and several branches
# landed as one batch. Offline: the remote is
# a local bare repository, a stub `gh` names another default branch and an open PR and serves each
# case's checks, a stub `sleep` returns at once, logging each wait and running the case's on-wait,
# and stub `bun`, `npm` and `pnpm` log each install, run the package's `prepare` script unless
# given --ignore-scripts, as the real ones do, and copy the lockfile into node_modules.
#
#   bash land_test.sh
set -euo pipefail

land=$(realpath "$(dirname "$0")/land.sh")
# By its real path: macOS's /var/folders is a link, which a script's own $PWD resolves
tmp=$(cd "$(mktemp -d)" && pwd -P)
trap 'rm -rf "$tmp"' EXIT
mkdir "$tmp/bin"
# The checks come from $GH_CI: check-runs<n>.json on the nth read, else check-runs.json, and
# status.json, each filtered by the --jq land.sh passes, as gh does.
cat >"$tmp/bin/gh" <<'STUB'
#!/usr/bin/env bash
set -euo pipefail
case "$1 $2" in
'repo view') echo trunk ;;
'pr list') [[ " $* " == *' land-batch/'* ]] || echo "7 OPEN https://github.com/o/r/pull/7" ;;
'pr create')
  printf '%s\n' "$@" >"$GH_CI/created"
  echo https://github.com/o/r/pull/8
  ;;
'pr close') echo "$3" >>"$GH_CI/closed" ;;
'pr view') echo OPEN ;;
'api --paginate')
  case $3 in
  */check-runs\?*)
    n=$(($(cat "$GH_CI/reads" 2>/dev/null || echo 0) + 1))
    echo "$n" >"$GH_CI/reads"
    f=$GH_CI/check-runs$n.json
    [[ -f $f ]] || f=$GH_CI/check-runs.json
    ;;
  */status\?*) f=$GH_CI/status.json ;;
  *) echo "gh stub: no $3" >&2; exit 1 ;;
  esac
  jq -r "$5" "$f"
  ;;
*) echo "gh stub: no $*" >&2; exit 1 ;;
esac
STUB
# shellcheck disable=SC2016 # the stub expands them, not this script
printf '#!/bin/sh\necho "$1" >>"$GH_CI/slept"\n[ ! -x "$GH_CI/on-wait" ] || "$GH_CI/on-wait"\n' >"$tmp/bin/sleep"
# Fails when $GH_CI/install-fails exists, as a frozen install of a stale lockfile does.
cat >"$tmp/bin/bun" <<'STUB'
#!/usr/bin/env bash
set -euo pipefail
dir=${PWD#"$WT"}
dir=${dir#/}
echo "${0##*/} $* in ${dir:-.}" >>"$GH_CI/installed"
[[ ! -e $GH_CI/install-fails ]] || { echo "lockfile had changes, but lockfile is frozen"; exit 1; }
if [[ " $* " != *' --ignore-scripts '* && -f package.json ]]; then
  prepare=$(jq -r '.scripts.prepare // empty' package.json)
  [[ -z $prepare ]] || sh -c "$prepare"
fi
declare -A lock=([bun]=bun.lock [npm]=package-lock.json [pnpm]=pnpm-lock.yaml)
mkdir -p node_modules
cp "${lock[${0##*/}]}" node_modules/.lock
STUB
ln -s bun "$tmp/bin/npm"
ln -s bun "$tmp/bin/pnpm"
chmod +x "$tmp/bin/gh" "$tmp/bin/sleep" "$tmp/bin/bun"
export PATH="$tmp/bin:$PATH" GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t
# The gate running this test may hold the machine's own
export AGENT_GATE_LOCK=$tmp/gate.lock
touch "$AGENT_GATE_LOCK"
failures=0 shown=''

# A fresh repository in $tmp/$1: master and a task branch ($branch, `task` unless $4 names one) in
# its own worktree ($wt, $3 or beside the main checkout), each with a commit the other lacks, both
# changing file f when $2 is "conflict".
setup() {
  local dir=$tmp/$1 shared=other
  [[ $2 == conflict ]] && shared=f
  git init -q --bare "$dir/remote.git"
  main=$dir/main wt=${3:-$dir/wt} branch=${4:-task}
  git init -q -b master "$main"
  git -C "$main" remote add origin "$dir/remote.git"
  echo base >"$main/f" && echo node_modules/ >"$main/.gitignore"
  git -C "$main" add f .gitignore && git -C "$main" commit -qm base
  git -C "$main" worktree add -q -b "$branch" "$wt"
  echo task >"$wt/$shared" && git -C "$wt" add . && git -C "$wt" commit -qm task
  echo master >"$main/f" && git -C "$main" commit -qam master
  git -C "$main" push -q -u origin master
  task_tip=$(git -C "$wt" rev-parse HEAD)
  remote=$dir/remote.git
  remote_master=$(git -C "$remote" rev-parse master)
  export GH_CI=$dir/ci WT=$wt MAIN=$main
  mkdir "$GH_CI"
  checks check-runs '[]'
  checks status '[]'
}

# Adds each lockfile path on master, pushed, as #103's master gained a workspace package.
base_locks() {
  local path
  for path; do
    mkdir -p "$main/$(dirname "$path")"
    echo "$case" >"$main/$path"
    git -C "$main" add "$path"
  done
  git -C "$main" commit -qm locks
  git -C "$main" push -q origin master
  remote_master=$(git -C "$remote" rev-parse master)
}
expect_installs() {
  [[ $(paste -sd ';' - 2>/dev/null <"$GH_CI/installed") == "$1" ]] || fail "the installs weren't \"$1\""
}

# Serves the JSON array $2 as the check runs, or statuses, in $GH_CI/$1.json (check-runs2: the
# runs on the second read).
checks() {
  local key=check_runs
  [[ $1 == status ]] && key=statuses
  printf '{"%s": %s}\n' "$key" "$2" >"$GH_CI/$1.json"
}
run() { printf '{"name": "%s", "status": "%s", "conclusion": %s}' "$@"; }
status() { printf '{"context": "%s", "state": "%s"}' "$@"; }

# Gives the repository a hook that prints a line and refuses.
hook() {
  printf '#!/bin/sh\necho "hook refused: busy"\nexit 1\n' >"$main/.git/hooks/$1"
  chmod +x "$main/.git/hooks/$1"
}

# Lands the task branch, keeping what it printed in $out; land.sh must refuse.
land_refuses() {
  if out=$(cd "$main" && bash "$land" "$branch" --into master "$@" 2>&1); then
    fail "land.sh $* succeeded"
  fi
}

# Lands the task branch, keeping what it printed in $out; land.sh must land it, merged or rebased.
lands() {
  out=$(cd "$main" && bash "$land" "$branch" --into master "$@" 2>&1) || fail "land.sh $* refused"
  grep -q '^landed ' <<<"$out" || fail "no landed line"
  ! git -C "$main" cherry "$(git -C "$remote" rev-parse master)" "$task_tip" | grep -q '^+' ||
    fail "the remote master lacks the task"
}
expect_unlanded() {
  [[ $(git -C "$remote" rev-parse master) == "$remote_master" ]] || fail "the remote master moved"
  [[ -d $wt ]] || fail "the worktree was removed"
}
expect_waits() {
  [[ $(paste -sd ' ' - 2>/dev/null <"$GH_CI/slept") == "$1" ]] || fail "the waits weren't \"$1\""
}

# Reports a failed expectation, with land.sh's output once per case.
fail() {
  echo "FAIL ($case): $1" >&2
  [[ $shown == "$case" ]] || printf '%s\n' "$out" | sed 's/^/  | /' >&2
  shown=$case failures=$((failures + 1))
}
expect_code() { grep -q "^land: $1: " <<<"$out" || fail "no $1 refusal"; }
expect_output() { grep -qF "$1" <<<"$out" || fail "the output lacks \"$1\""; }
expect_untouched() {
  [[ $(git -C "$wt" rev-parse HEAD) == "$task_tip" ]] || fail "the task branch moved"
  [[ -z $(git -C "$wt" status --porcelain) ]] || fail "the worktree is dirty"
  [[ ! -e $(git -C "$wt" rev-parse --path-format=absolute --git-path MERGE_HEAD) ]] ||
    fail "a merge is in progress"
  [[ ! -e $(git -C "$wt" rev-parse --path-format=absolute --git-path rebase-merge) ]] ||
    fail "a rebase is in progress"
}

case='clean merge'
setup clean-merge clean
# shellcheck disable=SC2016 # land.sh's check expands it, not this script
land_refuses --check 'echo "checked $LAND_COMMIT"; false'
expect_code CHECK_FAILED
expect_output "checked $(git -C "$wt" rev-parse HEAD)"
git -C "$wt" merge-base --is-ancestor master HEAD || fail "master wasn't merged in"
expect_installs ''

case='merge conflict'
setup merge-conflict conflict
land_refuses
expect_code MERGE_CONFLICT
[[ -n $(git -C "$wt" diff --name-only --diff-filter=U) ]] || fail "the conflict isn't left to resolve"

case='merge hook'
setup merge-hook clean
hook pre-merge-commit
land_refuses
expect_code HOOK_FAILED
expect_output 'hook refused: busy'
expect_untouched

case='rebase conflict'
setup rebase-conflict conflict
land_refuses --rebase
expect_code MERGE_CONFLICT
expect_untouched

case='rebase hook'
setup rebase-hook clean
hook pre-rebase
land_refuses --rebase
expect_code HOOK_FAILED
expect_output 'hook refused: busy'
expect_untouched

case='CI pending, then passing'
setup ci-pass clean
checks check-runs1 "[$(run check in_progress null)]"
checks check-runs "[$(run check completed '"success"'), $(run docs completed '"skipped"')]"
checks status "[$(status ext/ci success)]"
lands
expect_waits '15'
expect_output "checks passed on $(git -C "$remote" rev-parse --short=9 master): check, docs, ext/ci"

case='CI failing'
setup ci-fail clean
checks check-runs "[$(run check completed '"success"'), $(run lint completed '"failure"'), $(run slow queued null)]"
checks status "[$(status ext/ci error)]"
land_refuses
expect_code CI_FAILED
expect_output ': lint, ext/ci. Nothing landed'
expect_unlanded

case='CI pending past the timeout'
setup ci-timeout clean
checks check-runs "[$(run check completed '"success"'), $(run slow in_progress null)]"
land_refuses --ci-timeout 30
expect_code CI_TIMEOUT
expect_output 'after 30s: slow.'
expect_waits '15 15'
expect_unlanded

case='no checks'
setup ci-none clean
land_refuses
expect_code NO_CHECKS
expect_output 'within 120s of the push'
expect_waits '15 15 15 15 15 15 15 15'
expect_unlanded

case='--no-ci'
setup ci-skipped clean
lands --no-ci
[[ ! -e $GH_CI/reads ]] || fail "it read the checks"

# #103: merging master changed bun.lock, so the check ran on the dependencies installed before.
case='lockfile merged'
setup lock-merge clean
base_locks bun.lock web/package-lock.json app/pnpm-lock.yaml
lands --no-ci --check 'cmp bun.lock node_modules/.lock && cmp web/package-lock.json web/node_modules/.lock'
expect_installs 'pnpm install --frozen-lockfile --ignore-scripts in app;bun install --frozen-lockfile --ignore-scripts in .;npm ci --ignore-scripts in web'

# #155: the merge commit's hook judges the merged tree on the dependencies of its lockfile.
case='lockfile installed before the merge hook'
setup lock-hook clean
base_locks bun.lock
printf '#!/bin/sh\ncmp bun.lock node_modules/.lock\n' >"$main/.git/hooks/pre-merge-commit"
chmod +x "$main/.git/hooks/pre-merge-commit"
lands --no-ci
expect_installs 'bun install --frozen-lockfile --ignore-scripts in .'

case='lockfile rebased'
setup lock-rebase clean
base_locks web/package-lock.json
lands --no-ci --rebase --check 'cmp web/package-lock.json web/node_modules/.lock'
expect_installs 'npm ci --ignore-scripts in web'

case='lockfile merged by hand after a conflict'
setup lock-conflict conflict
base_locks bun.lock
land_refuses
expect_code MERGE_CONFLICT
expect_output 'run bun install --frozen-lockfile --ignore-scripts in . before git commit'
echo resolved >"$wt/f" && git -C "$wt" add f && git -C "$wt" commit -q --no-edit
task_tip=$(git -C "$wt" rev-parse HEAD)
lands --no-ci --check 'cmp bun.lock node_modules/.lock'
expect_installs 'bun install --frozen-lockfile --ignore-scripts in .'

# #144: a `prepare` script that installs git hooks writes into the .git every worktree shares,
# before the landing is pushed or even if it's refused.
case='lifecycle scripts skipped'
setup lock-scripts clean
for lockfile in bun.lock web/package-lock.json app/pnpm-lock.yaml; do
  dir=$main/$(dirname "$lockfile")
  mkdir -p "$dir"
  # shellcheck disable=SC2016 # the stub's shell expands it, not this script
  echo '{"scripts": {"prepare": "touch \"$(git rev-parse --git-common-dir)/prepared\""}}' >"$dir/package.json"
  git -C "$main" add "$dir/package.json"
done
base_locks bun.lock web/package-lock.json app/pnpm-lock.yaml
lands --no-ci --check 'cmp bun.lock node_modules/.lock'
[[ ! -e $main/.git/prepared ]] || fail "a prepare script ran"

case='install failing'
setup lock-fail clean
base_locks bun.lock
touch "$GH_CI/install-fails"
land_refuses --no-ci --check true
expect_code INSTALL_FAILED
expect_output 'lockfile is frozen'
expect_unlanded
expect_untouched

# #125: T3 Code makes a worker's worktree outside the repository, unlocked, on a branch it names,
# and the orchestrator lands it from the main checkout.
case='T3 worktree outside the repository'
setup t3 clean "$tmp/t3/worktrees/project/t3-1a2b" chore/t3-1a2b
mkdir "$wt/node_modules" && touch "$wt/node_modules/.installed"
lands --no-ci
[[ ! -e $wt ]] || fail "the T3 worktree is still on disk"
! git -C "$main" worktree list --porcelain | grep -qF "$wt" || fail "git still lists the T3 worktree"
! git -C "$main" rev-parse -q --verify "refs/heads/$branch" >/dev/null || fail "the local branch is kept"
[[ -z $(git -C "$remote" branch --list "$branch") ]] || fail "the remote branch is kept"

# Runs $1 during the landing's first wait for CI, which the second read of the checks ends.
on_wait() {
  checks check-runs1 "[$(run check in_progress null)]"
  checks check-runs "[$(run check completed '"success"')]"
  printf '#!/usr/bin/env bash\nset -euo pipefail\n%s\n' "$1" >"$GH_CI/on-wait"
  chmod +x "$GH_CI/on-wait"
}

case='base pushed to during the CI wait'
setup rival-push clean
git clone -q "$remote" "$tmp/rival-push/rival"
on_wait "cd '$tmp/rival-push/rival' && git commit -q --allow-empty -m rival && git push -q origin master"
land_refuses
expect_code BASE_PUSH_FAILED
[[ $(git -C "$remote" log -1 --format=%s master) == rival ]] || fail "the rival's push was overwritten"
[[ -d $wt ]] || fail "the worktree was removed"

case='local base moved during the CI wait'
setup rival-commit clean
on_wait "git -C '$main' commit -q --allow-empty -m rival"
land_refuses
expect_code TARGET_MOVED
expect_unlanded

# Has another session commit on the local base, and push that.
rival="git -C \"\$MAIN\" commit -q --allow-empty -m rival"
rival_pushes="$rival && git -C \"\$MAIN\" push -q origin master"
# A check that moves the base on its first run only
rival_once="echo checked; [[ -e \$GH_CI/moved ]] || { touch \"\$GH_CI/moved\" && $rival_pushes; }"
expect_checks() { [[ $(grep -c '^checked$' <<<"$out") == "$1" ]] || fail "it didn't check $1 times"; }
expect_rival() {
  git -C "$remote" log --format=%s master | grep -x rival >/dev/null || fail "the remote master lacks the rival's commit"
}

case='base moved during the check'
setup base-moved clean
land_refuses --no-ci --check "$rival_once"
expect_code UNCHECKED_HEAD
[[ $(git -C "$remote" log -1 --format=%s master) == rival ]] || fail "the task landed on a base it wasn't checked on"

case='--retries after the base moved during the check'
setup moved-retry clean
lands --no-ci --retries 1 --check "$rival_once"
expect_checks 2
expect_rival

case='--retries after the base moved during the CI wait'
setup ci-moved-retry clean
on_wait "$rival_pushes"
lands --retries 1
expect_rival

case='--retries used up'
setup retries-used clean
land_refuses --no-ci --retries 1 --check "echo checked; $rival_pushes"
expect_code UNCHECKED_HEAD
expect_checks 2

case='--retries on another refusal'
setup retries-other clean
land_refuses --no-ci --retries 3 --check 'echo checked; false'
expect_code CHECK_FAILED
expect_checks 1

case='base with unpushed commits'
setup unpushed clean
bash -c "$rival"
land_refuses --no-ci
expect_code BASE_UNPUSHED
expect_output ' rival'
expect_unlanded
expect_untouched

case='--wait-base until the commits are pushed'
setup wait-base clean
bash -c "$rival"
on_wait "git -C '$main' push -q origin master"
lands --no-ci --wait-base 60
expect_waits 15
expect_rival

case='--wait-base running out'
setup wait-base-out clean
bash -c "$rival"
land_refuses --no-ci --wait-base 30
expect_code BASE_UNPUSHED
expect_waits '15 15'
expect_unlanded

# The first stops in its CI wait until the second has started, so they overlap every time.
case='two landings at once'
setup turns clean
second=$tmp/turns/second
git -C "$main" worktree add -q -b second "$second"
echo second >"$second/second" && git -C "$second" add . && git -C "$second" commit -qm second
mkfifo "$GH_CI/waiting" "$GH_CI/go"
on_wait "echo >'$GH_CI/waiting'; read -r <'$GH_CI/go'"
(cd "$main" && timeout 60 bash "$land" task --into master --check "flock '$AGENT_GATE_LOCK' true") \
  >"$GH_CI/first.out" 2>&1 &
first_pid=$!
# shellcheck disable=SC2016 # the inner shell expands it
timeout 30 bash -c 'read -r <"$GH_CI/waiting"' || fail "the first never waited for its CI"
flock -n "$AGENT_GATE_LOCK" true || fail "the first holds the gate lock while it waits for CI"
(cd "$main" && timeout 60 bash "$land" second --into master --check 'test -e other') \
  >"$GH_CI/second.out" 2>&1 &
second_pid=$!
# shellcheck disable=SC2016
timeout 30 bash -c 'until grep -q "another landing" "$GH_CI/second.out"; do :; done' ||
  fail "the second didn't wait for its turn"
expect_unlanded
# shellcheck disable=SC2016
timeout 30 bash -c 'echo >"$GH_CI/go"' || fail "the first isn't waiting any more"
wait "$first_pid" || fail "the first was refused"
wait "$second_pid" || fail "the second, whose check wants the first's work, was refused"
out=$(cat "$GH_CI/first.out" "$GH_CI/second.out")
for path in other second; do
  git -C "$remote" cat-file -e "master:$path" 2>/dev/null || fail "the remote master lacks $path"
done

# CI can only run beside the check if the remote has the commit by then.
case='pushed before its check'
setup pushed-first clean
# shellcheck disable=SC2016 # land.sh's check expands them
lands --no-ci --check '[[ $(git ls-remote origin "refs/heads/$LAND_BRANCH" | cut -f1) == "$LAND_COMMIT" ]]'

# Adds the branch `second` in a worktree of its own ($second), which writes its name to file $1, and
# a title and body for the batch's PR.
add_second() {
  second=${main%/main}/second
  git -C "$main" worktree add -q -b second "$second" task~1
  echo second >"$second/$1" && git -C "$second" add . && git -C "$second" commit -qm second
  second_tip=$(git -C "$second" rev-parse HEAD)
  echo 'Both.' >"$GH_CI/body"
  batch=(second --no-ci --title Both --body-file "$GH_CI/body")
}
expect_batch_gone() {
  [[ -z $(git -C "$main" branch --list 'land-batch/*') ]] || fail "the batch's branch is kept"
  [[ $(git -C "$main" worktree list --porcelain | grep -c '^worktree ') == 3 ]] || fail "the batch's worktree is kept"
  [[ -z $(git -C "$remote" branch --list 'land-batch/*') ]] || fail "the remote keeps the batch's branch"
}

case='batch'
setup batch clean
base_locks bun.lock
add_second added
lands "${batch[@]}" --closes 3 --closes 4 --check 'test -e other && test -e added && cmp bun.lock node_modules/.lock'
git -C "$main" merge-base --is-ancestor "$second_tip" "$(git -C "$remote" rev-parse master)" ||
  fail "the remote master lacks the second branch"
[[ ! -e $wt && ! -e $second ]] || fail "a landed branch's worktree is kept"
[[ $(git -C "$main" branch --format='%(refname:short)') == master ]] || fail "a landed branch is kept"
[[ $(git -C "$remote" branch --format='%(refname:short)') == master ]] || fail "the remote keeps a branch"
[[ $(grep -c 'Closes #[34]$' "$GH_CI/created") == 2 ]] || fail "the PR doesn't close both"

case='batch conflict'
setup batch-conflict clean
add_second other
land_refuses "${batch[@]}"
expect_code MERGE_CONFLICT
expect_output 'merging second into master after task fails with conflicts in other'
expect_unlanded
expect_untouched
expect_batch_gone

case='batch failing its check, then landing'
setup batch-check clean
add_second added
land_refuses "${batch[@]}" --check false
expect_code CHECK_FAILED
expect_unlanded
expect_untouched
[[ $(git -C "$second" rev-parse HEAD) == "$second_tip" ]] || fail "the second branch moved"
expect_batch_gone
[[ $(cat "$GH_CI/closed") == 8 ]] || fail "the refused batch's PR is open"
land_refuses "${batch[@]}" --check 'git switch -q --detach && false'
expect_batch_gone
echo fixed >"$second/added" && git -C "$second" commit -qam fix --amend
lands "${batch[@]}"

case='--retries after the base moved during a batch'
setup batch-moved clean
add_second added
lands "${batch[@]}" --retries 1 --check "$rival_once"
expect_checks 2
expect_rival
[[ $(cat "$GH_CI/closed") == 8 ]] || fail "the first try's PR is open"
[[ $(git -C "$main" branch --format='%(refname:short)') == master ]] || fail "a landed branch is kept"
[[ $(git -C "$remote" branch --format='%(refname:short)') == master ]] || fail "the remote keeps a branch"

# A branch of the user's that looks like a batch's is theirs, and so is a commit made in the batch.
case='batch beside work that looks like its own'
setup batch-foreign clean
add_second added
git -C "$main" branch land-batch/task master
land_refuses "${batch[@]}" --check 'git commit -q --allow-empty -m mine && git branch -f mine && false'
expect_code CHECK_FAILED
expect_output "holds changes or commits this landing didn't make"
git -C "$main" rev-parse -q --verify land-batch/task >/dev/null || fail "another's branch was deleted"
kept=$(sed -n "s/^land: warning: \(.*\) holds changes.*/\1/p" <<<"$out")
[[ $(git -C "$kept" log -1 --format=%s) == mine ]] || fail "the commit's worktree was removed"
rm -rf "$kept"

case='LAND_TURN set by the caller'
setup forged-turn clean
out=$(
  cd "$main"
  export LAND_TURN=$BASHPID
  bash "$land" task --into master --no-ci 2>&1
  exit $? # keeps this shell, whose pid LAND_TURN names, as the script's parent
) && fail "land.sh landed without its turn"
expect_code TURN_LOST
# A lock that others can share is no turn either
out=$(cd "$main" && LAND_TURN=1 flock -s .git/land.lock bash "$land" task --into master --no-ci 2>&1) &&
  fail "land.sh landed on a shared lock"
expect_code TURN_LOST
expect_unlanded
expect_untouched

case='run under the gate lock'
setup outer-lock clean
out=$(cd "$main" && flock "$AGENT_GATE_LOCK" bash "$land" task --into master --no-ci 2>&1) &&
  fail "land.sh ran while holding the gate lock"
expect_code GATE_LOCK_HELD
expect_unlanded
expect_untouched

# flock -o closes the lock to the script, and --check would then wait for it for ever.
case='run under a gate lock the script was not given'
setup closed-lock clean
out=$(cd "$main" && flock -o "$AGENT_GATE_LOCK" timeout 20 bash "$land" task --into master --no-ci \
  --check "flock '$AGENT_GATE_LOCK' true" 2>&1) && fail "land.sh ran while an ancestor holds the gate lock"
expect_code GATE_LOCK_HELD
expect_untouched

# Starts a landing that stops where $GH_CI/ready is written until $GH_CI/go is, then kills the
# process the caller started, which holds its turn, and lets what is left of it go on.
killed_landing() {
  mkfifo "$GH_CI/ready" "$GH_CI/go"
  (cd "$main" && exec bash "$land" task --into master --no-ci "$@") >"$GH_CI/out" 2>&1 &
  local pid=$!
  # shellcheck disable=SC2016 # the inner shell expands it
  timeout 10 bash -c 'read -r <"$GH_CI/ready"' || fail "the landing never got there"
  kill -TERM "$pid"
  wait "$pid" 2>/dev/null && fail "the killed landing succeeded"
  flock -w 10 "$main/.git/land.lock" true || fail "the killed landing keeps its turn"
  # shellcheck disable=SC2016
  timeout 10 bash -c 'echo >"$GH_CI/go"' || true # nobody reads it once all of it is dead
  # Long enough for a survivor to land, which takes a tenth of this
  read -r -t 1 <> <(:) || true
  out=$(cat "$GH_CI/out")
}

case='killed during its check'
setup killed-check clean
killed_landing --check "echo >'$GH_CI/ready'; read -r <'$GH_CI/go'"
expect_unlanded

case='killed in the pre-push hook of the base'
setup killed-push clean
# shellcheck disable=SC2016 # the hook expands them
printf '#!/usr/bin/env bash\nread -r _ _ ref _\n[[ $ref == */master ]] || exit 0\necho >"$GH_CI/ready"\nread -r <"$GH_CI/go"\n' \
  >"$main/.git/hooks/pre-push"
chmod +x "$main/.git/hooks/pre-push"
killed_landing
expect_unlanded

case='a process the check left running'
setup left-running clean
lands --no-ci --check "tail -f /dev/null >/dev/null 2>&1 & echo \$! >'$GH_CI/left'"
flock -n "$main/.git/land.lock" true || fail "it keeps the next landing waiting"
kill "$(cat "$GH_CI/left")"

# --help names every flag the parser takes, so a flag added to one is added to the other.
case='--help lists every flag'
out=$(bash "$land" --help 2>&1) && fail "--help exited 0"
for flag in $(sed -n '/^while ((\$# > 0)); do$/,/^done$/p' "$land" | sed -n 's/^  \(-[a-z| -]*\)).*/\1/p' | tr -d '|'); do
  grep -qE -- "(\[| )$flag( |\])" <<<"$out" || fail "--help leaves out $flag"
done

((failures == 0)) || exit 1
echo "land_test: ok"
