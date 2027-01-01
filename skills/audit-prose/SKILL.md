---
name: audit-prose
description: Audits existing agent-facing prose. Moves rules a check can enforce into code, types, lints or tests, and tests blind which other passages can go. Use when asked to audit, prune or shrink AGENTS.md, CLAUDE.md, skills or rules.
compatibility: The comparison needs Linux, Bun to run `@benfeather/skill-evals` in a release that has `prove`, and a credential for each agent CLI it drives.
---

# Audit prose

Audit the instruction text the user names, or else the repository's `AGENTS.md`, `CLAUDE.md`, skills and rules. Asked only to audit, report how each passage sorts and change nothing.

## Sort each passage

- **It restates.** Delete factual restatements of code or config, and rules an existing check already enforces.
- **A check could enforce it.** Build the strongest check that fits, in the order the `writing-for-agents` skill gives. Delete the line in the same change, and only after you have seen the check fail on the violation. A check you only sketched, or one for code outside your scope, deletes nothing: propose it in your report.
- **It asks for judgement** no check can make. Name a case exercising each judgement passage before cutting it. Uncovered passages stay.

## Compare two arms

The arms differ only in the passage. Make the arm without the passage the `keep.baseline`. Pool at least two cases per passage, with one for each behaviour the passage protects.

- **A case is one decision**: a short situation where the passage should change the agent's next move, capped by `maxCalls` at about ten model calls, with a check on that move.
- **`"by": "checks"`** wherever a deterministic check can tell. It costs two runs an arm, a third in an arm whose check results differ, and no grader call.
- **`"by": "grader"`** only where none can, such as the quality of a spec. With `--orders one` and no asked checks it costs two runs an arm, four judgements and at most one summary.
- **Model, effort and grader**: the user's choice, then the project's `docs/agents/models.md`, then the cheapest that does the job well.

Run it with `skill-evals prove`, through [`scripts/evals.sh`](scripts/evals.sh) from any repository. `prove` registers the cases and their runs before its first run, refuses an agent it can't seal, and is the only way to a verdict: `scorecard --pool` on a pool that isn't as registered is exploratory. Where the installed version has no `prove`, tell the user the comparison waits for the release that has it.

The grader's sides alternate and skill, CLI and model names are scrubbed, but the prompt and rubric pass through unchanged. Inspect the grader's inputs, which `grader-inputs` prints, for clues to which arm had the passage. If they reveal the arm, treat the proof as inconclusive.

Exclude a run where `activation.json` doesn't show the on-demand passage loaded, or where the transcript shows access to the other arm, sealed or not. Treat any such exclusion as inconclusive.

## The cost is the user's

Tell the user the comparison's size first. Use `forecast` where recorded costs exist and name the calls it can't price. Without approval, run at most one case once for the audit, with deterministic checks only, in a separate runs directory: a run in the proof's own directory can invalidate its registration. Get the user's yes to the maximum remaining runs and grader calls before starting them.

## Act on the verdict

Delete only on a registered cut verdict and a passing case without the passage for each protected behaviour. An inconclusive verdict leaves the passage in place, and further testing needs a fresh registered comparison, not more runs added after seeing results.

Report each new check with its failing output, each verdict with the model and effort it ran on, and each passage left untested with the case it lacks.

When the audit changed files, then load the `verify` skill before calling the work done.
