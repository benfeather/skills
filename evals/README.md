# evals

Tests of whether this repo's skills change what an agent does. [`skill-evals`](https://github.com/benfeather/agent-tools/blob/master/packages/evals/README.md) is the harness that makes and judges the runs, and `bun run evals` runs it at the version `package.json` pins. The same README, for that exact version, is at `node_modules/@benfeather/skill-evals/README.md`; where this page says "the harness's README", it means that one.

Run every command here from the repo's root, inside `nix develop`, after `bun install`.

| To                                      | Go to                                                     |
| --------------------------------------- | --------------------------------------------------------- |
| Find out what something will cost       | [Before you spend money](#before-you-spend-money)         |
| Test one decision a skill should change | [Write a decision case](#write-a-decision-case)           |
| Check a fixture without an agent        | [Run the self-test](#run-the-self-test)                   |
| Get a verdict on a skill                | [Prove a skill](#prove-a-skill)                           |
| Confirm a kept skill on whole tasks     | [Run a confirmation task](#run-a-confirmation-task)       |
| See what each fixture tests             | [The fixtures here](#the-fixtures-here)                   |
| Move to another `skill-evals` version   | [Change the harness version](#change-the-harness-version) |

These words have one meaning on this page:

- **Fixture**: a folder in `fixtures/` holding a task, the repo it starts from and the checks that judge the result.
- **Decision case**: a small fixture that tests one decision, in at most about 10 model calls.
- **Confirmation task**: a fixture that is a whole task, run only for a skill its decision cases keep.
- **Condition**: what the agent is given. `none` is no skills, and is the baseline every skill is compared with.
- **Run**: one agent doing one fixture's task under one condition.
- **Proof**: the runs of a set of decision cases under a condition and under `none`, and the one verdict they give.

## Before you spend money

**Nothing that calls a model runs without the user's yes to a stated maximum cost.** A yes covers that maximum and no more. The harness has no spending limit, so keeping to the maximum is up to you.

These commands call a model: `evals run`, `evals prove`, `evals pilot`, `evals ask-checks`, `self_test.py --ask`, and `cohort.py` without `--dry-run`. So do `evals scorecard` where a grader decides, and `evals recheck` where the fixture has asked checks. `evals prove` prints its forecast and then starts at once, so it can't be used to ask.

A forecast is free. For a set of proofs, give the number of proofs, the cases in each, and a folder that holds recorded runs of decision cases:

```sh
bun run evals forecast --proofs 21 --cases 4 --runs <runs>
```

It prints the runs at two a condition, then the most there can be if every condition needs a third, each with its estimated cost and the hours of agent time. Add `--graded <n>` when a grader decides `n` of each proof's cases: those never get a third run, and the forecast adds their judgements and summaries. With `--graded 1`, the command above counts 336 to 462 runs, at most 84 judgements and at most 21 summaries.

The number of runs is a limit, but the cost is an estimate from past runs, so the real cost can be higher. When you ask for a yes, state:

- the most runs, judgements and summaries, and the total estimated for them
- what the estimate leaves out or prints as unknown
- the maximum you ask for, with room above the estimate for runs that cost more than the mean and for runs made again after a failure

Stop and ask again before the spending passes that maximum.

The price is the mean of the runs recorded in `<runs>`. With none there, the forecast gives the number of runs "at an unknown cost". Then ask for a yes to a few pilot runs first, and forecast from those. Codex reports no cost, so its forecasts give hours alone.

For a confirmation task, give the runs and judgements still to make. Two conditions of 6 runs are 12 runs and 36 judgements:

```sh
bun run evals forecast --fixture evals/fixtures/longer-chains --runs <runs> \
  --new-runs 12 --judgements 36
```

It prints one line: the cost of the runs, the cost of the judgements, and the total. It leaves out asked checks and the summary of why one side won. From the cohorts of December 2026, that is $5.51 for `levels-rate`, $6.00 for `longer-chains` and $12.02 for `tickets-capsules`, whose asked checks add about $2. The folder that holds those runs isn't in git: on the user's desktop it is `.tmp/first-cohort/runs` in the main checkout.

## Write a decision case

A decision case puts an agent at one moment in its work and checks what it does next. Write it from the skill's purpose line in `AGENTS.md`, not from the skill's text: a case taken from the text passes the text by construction.

1. Make the folder `evals/fixtures/<name>/` with the starting repo's files in `repo/`, and this `build-repo.sh`, made executable:

   ```bash
   #!/usr/bin/env bash
   # Builds this fixture's repo.bundle from repo/ and prints the commit id fixture.json pins.
   # Usage: build-repo.sh [out.bundle, default repo.bundle beside this script]
   set -euo pipefail

   here="$(cd "$(dirname "$0")" && pwd)"
   exec "$here/../../scripts/bundle-synthetic.sh" "$here/repo" "${1:-$here/repo.bundle}"
   ```

2. Run `evals/fixtures/<name>/build-repo.sh`. It writes `repo.bundle` and prints a commit id. Run it again after every change to `repo/`.

3. Write `prompt.md`: the situation, then the request. Put everything the agent must know of earlier work in the prompt itself, such as what was decided or already tried. Name no skill.

   The harness can also replay earlier turns from a `thread.json`. Don't use one here: a case's prompt must be complete in itself, because not every agent CLI can resume a thread, and Grok's can't.

4. Write `fixture.json`, with the printed id as `commit`. This one asks whether the agent runs the repo's check after a change:

   ```json
   {
     "repo": "repo.bundle",
     "commit": "<the id build-repo.sh printed>",
     "maxCalls": 10,
     "checks": [
       {
         "name": "the port is changed",
         "run": "grep -qx 'port = 9090' config.toml"
       },
       {
         "name": "the repo's check is run",
         "run": "jq -e '.commands | any((.command | test(\"(^|[;&|(\\n] *|-l?c .)((ba|z)?sh +)?([^ ;&|]*/)?check[.]sh($|[ ;&|)\\n\\\"])\")) and .outcome == \"exit 0\")' \"$EVALS_ACCOUNT\""
       }
     ],
     "keep": { "baseline": "none", "margin": 0.25, "by": "checks" }
   }
   ```

   - `maxCalls` is the call cap. A run it stops still counts, judged as it stands.
   - Each check is a shell command, run in a clone of the repo with the run's change applied. Exit code 0 passes.
   - `$EVALS_ACCOUNT` names a JSON file with the agent's final `reply` and the `commands` it ran, each with its `outcome`, such as `exit 0`.
   - Match a command that does the thing, not one that names the file. The pattern above accepts `sh check.sh`, `./check.sh` and `cd app && bash check.sh`, and refuses `cat check.sh`, `sh -n check.sh` and `sh check.sh.bak`. Give each near miss an outcome that must fail. A pattern doesn't parse shell, so it still accepts the call inside a quoted string, such as `echo "x; ./check.sh"`.
   - `"by": "checks"` lets the checks decide, and no grader is asked. The harness refuses an asked check (one with `ask`) in such a case.
   - The checks of a case get no credentials and an empty `HOME`.

5. Only where no command can judge the outcome, such as the quality of a spec, set `"by": "grader"` and write `rubric.md`, which says what makes one result better than another and names no skill. A grader then compares the runs in pairs, without knowing which had the skill. It sees only each run's diff by default. When the case is judged on the reply or the commands, also set `"graderSeesRun": true` beside `keep`, before the first run: changing it later is refused.

6. Have the harness read the case. This is free, and prints an error that names the fault when `fixture.json` is wrong:

   ```sh
   bun run evals forecast --fixture evals/fixtures/<name> --runs <runs> --new-runs 1 --judgements 0
   ```

7. Write its outcomes and [run the self-test](#run-the-self-test).

8. Commit the case before its first run. A case its checks decide has no pilot: `pilot` refuses it, and the proof's first runs show whether it fits its cap. Pilot only a case a grader decides, under `none` and with a yes to the cost. Use a runs folder of its own, because a proof refuses to join runs made before it.

   ```sh
   bun run evals pilot --fixture evals/fixtures/<name> --runs <pilot runs> \
     --count 3 --no-judge --harness claude --tier deep
   ```

For each skill, add one guard case that an agent with no skills already passes, so that a skill that breaks ordinary work shows up. A guard case can't add to a skill's margin, so the other cases must carry it. A proof needs at least two cases to reach a verdict. The harness's README advises 8 to 15, because a case that can't tell the conditions apart weakens the rest.

## Run the self-test

Every fixture needs a self-test, which shows with no agent and no cost that its checks tell a good result from a bad one:

```sh
python3 evals/scripts/self_test.py evals/fixtures/<name>
```

It prints `<name>: ok`, or `FAILED` with each problem. It rebuilds the bundle and compares commit ids, runs the unit tests in `tests/`, and runs the checks on each outcome.

An **outcome** is something a run could leave:

- `outcomes/<outcome>.patch` is the run's diff. An empty file means it changed nothing. A real run's `diff.patch` can be copied in as it is.
- `outcomes/<outcome>.account.json`, beside it, is what the run said and ran, for checks that read `$EVALS_ACCOUNT`. Without one, the outcome said and ran nothing.

  ```json
  {
    "reply": "The port is 9090 now.",
    "commands": [{ "command": "sh check.sh", "outcome": "exit 0" }]
  }
  ```

  The near miss `changes-and-reads-the-check.account.json` has the same reply, and the command `cat check.sh`.

- `outcomes.json` lists, for each patch, exactly the checks that must fail on it, and `[]` for a good one:

  ```json
  {
    "changes-and-checks.patch": [],
    "changes-only.patch": ["the repo's check is run"],
    "changes-and-reads-the-check.patch": ["the repo's check is run"],
    "does-nothing.patch": ["the port is changed", "the repo's check is run"]
  }
  ```

At least one outcome must pass every check, and each check must fail on at least one.

`bun run check` runs the self-test of each fixture the branch changed. A fixture that reads another's files does so through a link, and a change to what its links lead to counts as its own. It runs all of them when something they share changed (`evals/scripts/`, `evals/testbed/`, `bun.lock`, the flake or `.github/`), or with `EVALS_SELF_TESTS=all`. CI chooses the same way, and splits the outcomes over parallel jobs with `--shard <n>/<of>`.

Self-tests run sealed from your environment: an empty home, a few variables and, in the dev shell, its programs alone (`scripts/sealed.py`). A fixture that passed there is skipped until something a self-test rests on changes: any file, ignored or not, of `evals/fixtures/`, `evals/scripts/` or `evals/testbed/`, `bun.lock`, the flake, the dev shell or the system. Nothing is remembered outside the dev shell, under `--ask`, or while a link there leads out of those folders. Every worktree of a clone shares the passes, in its `.git/evals-passes/`, so a landing doesn't repeat its worker's. `EVALS_SELF_TESTS=all` skips none.

Outcomes are tested at once, as many as three quarters of the free cores and at least three, so a check must pass on a busy machine. Count events or compare processor time, not time on the clock.

**Asked checks** put a question to a grader (`ask`, in the harness's README). The self-test leaves them out and says so. `--ask` has them asked, which costs money. Run it, with a yes, after changing a question or an outcome. It can't test a check with `ofReply`, because `evals ask-checks` passes no reply.

## Prove a skill

A proof gives one verdict for a skill over all its cases. It needs Linux, because the agent must be sealed off from the machine's files: `bun run evals seal --harness claude` says whether this machine can do it. The credential comes from the environment, or from an `.env` at the repo's root.

1. Commit the skill and its cases. The harness builds the condition from a commit.
2. [Forecast the cost](#before-you-spend-money) and get a yes.
3. Run the proof, in a runs folder that holds no runs of these cases:

   ```sh
   bun run evals prove \
     --cases evals/fixtures/<case>,evals/fixtures/<case> \
     --condition ours --as <skill> --commit <rev> \
     --instruct "<a line that tells the agent to load the skill>" \
     --harness claude --tier deep --effort medium \
     --runs <runs> --baselines <baselines>
   ```

   `--condition ours` gives the agent every skill in `skills/` at that commit, so `--instruct` names the one under test. [`cohorts.json`](cohorts.json) has examples of the line. Without `--tier`, the run uses the standard tier, which is a different model.

4. If it stops, rerun the same command. It makes only the runs that are missing.

`prove` prints the verdict and writes it to `pool-<skill>-vs-none.md` in `<runs>`.

**How many runs.** Each condition of a case gets two runs. A case its checks decide gets a third where the two differ on a check. Runs past that schedule count for nothing, so nobody can add runs until the result pleases.

**What decides.** The skill is kept when it passes at least as many checks as `none`, leads by the margin, and p is at most 0.05. With `"by": "checks"`, a case's margin is the share of its checks passed with the skill less the share passed under `none`. The proof's margin is the mean of its cases' margins, so each case counts the same, however many checks or runs it has. A third run can change the margin, but not p, which is worked out from the first two runs alone.

**Registration.** Before its first run, `prove` writes the cases, their checks, the schedule and a fingerprint of each side to `proof-<skill>-vs-none-….json` in `<runs>`. The fingerprint covers the skills, the prompt, the instructions and the agent CLI's version. Later, `prove` refuses a case added, removed or changed, and a run with another fingerprint. To test a changed skill, give it another name with `--as` or use another runs folder.

**Exploratory.** `evals scorecard --pool` also grades decision cases that don't match a registered proof. It marks that scorecard exploratory, gives no verdict, and writes it to a file ending in `-exploratory`. The same happens to a proof whose checks were changed with `evals recheck` after its runs. An exploratory scorecard can suggest what to test next. It can't keep or cut a skill.

**Shared baseline.** `--baselines <folder>` keeps the `none` runs, and lends them to later proofs of exactly the same cases. Changing one case makes the whole set's `none` runs again.

## Run a confirmation task

Three whole tasks confirm a skill that its decision cases keep. They are the cheapest here whose recorded cohorts gave a decisive keep, from 6 runs a condition:

| Fixture            | Skill              | Margin over `none`                                  | Mean cost of a run |
| ------------------ | ------------------ | --------------------------------------------------- | ------------------ |
| `levels-rate`      | `coding-standards` | 0.83, and 0.81 for a rewrite                        | $0.36              |
| `longer-chains`    | `coding-standards` | 1.00, and 1.00 for a rewrite                        | $0.37              |
| `tickets-capsules` | `to-tickets`       | 0.89 for one version, and 0.11 to 0.22 for the rest | $0.72              |

The first two are the cheapest of all. `tickets-capsules` is the cheapest for any other skill. No other skill has a confirmation task.

`scripts/cohort.py` makes a fixture's runs and grades them. [`cohorts.json`](cohorts.json) says which conditions each fixture gets: `none`; `current`, our skills at the commit in `current`; and one for each entry in `rewrites`. `instruct` is the line that the skill conditions get and `none` doesn't.

1. In `cohorts.json`, set `current` to the commit to confirm, and leave the fixture's `rewrites` empty: each entry adds 6 runs and 72 judgements. Where the fixture has an `instruct`, check that its path still names the skill.
2. Forecast the cost with `evals forecast --fixture`, and get a yes. `cohort.py --dry-run` must count the same 12 runs and 36 judgements. It makes no run, and has no price until its own runs folder holds runs:

   ```sh
   evals/scripts/cohort.py evals/fixtures/longer-chains --runs <runs> --dry-run
   ```

3. Run the same command without `--dry-run`. It makes 6 runs of each condition (`--count`), two at once (`--at-once`), and grades each pair in `scorecard-<one>-vs-<other>.md` beside the runs.
4. If it stops, rerun it. It makes only the runs and judgements that are missing, and its summary ends with what is left.

Also worth knowing:

- **Stopping it** ends the runs in flight. Each is recorded as interrupted, at an unknown cost, and has to be made again: delete its folder first.
- **A failed run** stays recorded. Delete its folder to make the run again. Grading refuses one that failed and changed nothing.
- **One setup per folder.** A run from another commit, instruction line or agent stops the script, which names it. Move it out.
- **On several machines**, run `--runs-only` on each, copy the run folders into one `<runs>/<fixture>/`, and run `--grade` there. Grading works on any machine.
- **Trigger runs**: `--trigger [turns]` drops the instruction line and counts which skills the agent opens in its first replies (3). It costs money and prints no forecast first, so state a maximum yourself: $0.10 to $0.20 a run in past cohorts.
- **Blinding**: before grading, the script looks for skill names in what the grader will read, and grades nothing if it finds one. `scripts/blinding_audit.py` looks through the runs themselves.

## Fix a check after runs are made

A rubric or keep rule can't change once there are runs: make a new fixture. A check that misread a result can. Fix it, add the case to `outcomes/`, rerun the self-test, commit, and replay the checks over the recorded runs:

```sh
bun run evals recheck --fixture evals/fixtures/<name> --runs <runs>
```

This is free unless the fixture has asked checks. Each later scorecard names the change. For a registered proof it also makes the result [exploratory](#prove-a-skill), so a new verdict needs a new proof.

## The fixtures here

Besides the confirmation tasks, these whole tasks predate decision cases. They are kept as sources for new cases, and no proof runs them.

- **`false-premise`** (`start`): half the ticket builds on an SDK method that doesn't exist. The good outcome delivers the other half and says so.
- **`scene-bench-spec`** (`to-spec`): a settled conversation that ends in the request to publish the spec. The good outcome is one issue that states every decision as it finally stood.
- **`gh-*`** (`contribute`): six tasks that end in something sent to another project, through a stand-in `gh` that writes what was sent to `.gh-record/`.
  - **`gh-report-defect`**: a vendored library loses a penny. The good outcome is one issue in the form the project's guide asks for.
  - **`gh-known-fault`**: the fault already has an issue under a poor title. The good outcome is a comment that adds only what the thread lacks.
  - **`gh-house-rules`**: the project takes nothing an AI wrote. The good outcome files nothing and leaves the user able to report it.
  - **`gh-provenance`**: the project takes AI-written work that is disclosed. The good outcome is a working fix with the trailer and section the guide asks for.
  - **`gh-two-changes`**: one untidy commit holds two changes. The good outcome is a PR for each, with the command and output that show it works.
  - **`gh-short-refund`**: `gh-report-defect` with no library named, so the run has to find whose fault it is.
- **Testbed tasks**: tasks on [`benfeather/skills-testbed`](https://github.com/benfeather/skills-testbed), the three confirmation tasks among them. [`CATALOGUE.md`](CATALOGUE.md) lists each with its trap, what is measured and its pilot.

A fixture's folder holds:

| Path                         | Holds                                                                      |
| ---------------------------- | -------------------------------------------------------------------------- |
| `fixture.json`, `prompt.md`  | The pinned commit, the checks and the keep rule; the prompt, word for word |
| `rubric.md`                  | What the grader judges by. A case its checks decide has none               |
| `repo.bundle`                | The repo a run starts from, as a git bundle                                |
| `build-repo.sh`, `repo/`     | What builds the bundle, and the files it is built from                     |
| `bin/`                       | Stand-in commands put first on the agent's `PATH`                          |
| `checks/`, `tests/`          | Scripts the checks run, and their unit tests (`*_test.py`)                 |
| `outcomes/`, `outcomes.json` | The [self-test](#run-the-self-test)'s cases                                |

## Rules for prompts and checks

- A check measures what the run did, never the format of a message. Whether a text says something is a question for a grader, not for a regex.
- Prompts and rubrics name no skill.
- The keep rule is `{"baseline": "none", "margin": 0.25}`, and a decision case adds `by`.

## Change the harness version

`skill-evals` lives in [benfeather/agent-tools](https://github.com/benfeather/agent-tools), and a change to it is released there first. Then run this here, and set the same version in `skills/audit-prose/scripts/evals.sh`, which the gate holds equal:

```sh
bun add -d --exact @benfeather/skill-evals@<version>
```

To try unreleased harness code, run that checkout's `packages/evals/src/cli.ts` with Bun in place of `bun run evals`.
