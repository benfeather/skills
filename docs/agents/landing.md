# Landing a change

How a ticket's work reaches `master`.

## The gate

`bun run check` is the gate: it runs every check (`package.json` lists them) and a change lands only when it exits 0. When it fails on formatting, `bun run fmt:fix` rewrites the files; rerun the gate after.

Run it in the dev shell, `nix develop --command bun run check`, since outside it the fixtures' programs are missing. Run one gate at a time on a machine, under the lock every agent shares so gates queue: `flock /tmp/agent-gate.lock nix develop --command bun run check`. Start it when the one-minute load is under 20 (`uptime`).

To land, give `land.sh` the lock inside its check: `--check 'flock /tmp/agent-gate.lock nix develop --command bun run check'`. Landings of this repository queue by themselves, and the lock is free while one waits for CI. On Linux, `land.sh` refuses to run while it or a process it runs in holds that lock (`GATE_LOCK_HELD`).

A fixture's self-test that passed in the dev shell is remembered for every worktree of the clone, until anything it rests on changes, so a landing doesn't repeat its worker's. `EVALS_SELF_TESTS=all` runs every one regardless, and a landing doesn't need it: a change that reaches every fixture selects them all.

CI is the second gate: `.github/workflows/ci.yml` runs `bun run check` on Linux for every push to `master` and every PR, in the flake's `gate` shell, which leaves out Godot. On a PR, parallel jobs in the full dev shell self-test the fixtures it can have broken, chosen as the local gate chooses them. A PR that touches no eval code has none to test. `land.sh` opens the PR, runs the gate locally while the PR's CI runs, then waits for every job of that CI on the commit it lands and refuses a red one, so a red CI run means something differs between the two machines, not that the local gate can be skipped.

To run the gate as CI does, on Linux: `nix develop --command scripts/dev-shell-check.sh`, then `nix develop --command bun run check`. `EVALS_SELF_TESTS=all` self-tests every fixture. The check names any program the shell lacks, and a Bun that differs from `package.json`'s `packageManager`: bump `flake.lock` (`nix flake update`) to match.

## Branches and worktrees

- **One ticket, one branch.** A branch gets its own PR to `master`, or shares one with other reviewed branches that `land.sh` lands as a batch.
- **Workers** do a ticket in the worktree T3 Code makes for them (`delegate_task` with `isolation: "worktree"`), on the branch T3 names, and commit there. A worker on this machine never pushes; one on another machine pushes its branch, which the orchestrator can't otherwise read. The PR title carries the ticket number: `<summary> (#<n>)`.
- **The orchestrator** pushes the branch, opens its PR to `master` and lands it, all with the `orchestrator` skill's `land.sh` in the form above. Never merge the PR on GitHub.
