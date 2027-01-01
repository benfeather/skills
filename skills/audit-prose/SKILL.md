---
name: audit-prose
description: Audits existing agent-facing prose. Moves rules a check can enforce into code, types, lints or tests, and tests blind which other passages can go. Use when asked to audit, prune, shorten or cut a passage from AGENTS.md, CLAUDE.md, a skill or rules.
compatibility: The comparison needs Linux, Bun to run `@benfeather/skill-evals`, and a credential for each agent CLI it drives.
---

# Audit prose

Audit the instruction text the user names, or else the repository's `AGENTS.md`, `CLAUDE.md`, skills and rules. Asked only to audit, report how each passage sorts and change nothing.

## Sort each passage

- **It restates.** Delete factual restatements of code or config, and rules an existing check already enforces.
- **A check could enforce it.** Build the strongest check that fits, in the order the `writing-for-agents` skill gives. Delete the line in the same change, and only after you have seen the check fail on the violation. A check you only sketched, or one for code outside your scope, deletes nothing: propose it in your report.
- **It asks for judgement** no check can make. Name a case exercising each judgement passage before cutting it. Uncovered passages stay.

## Compare two arms

The arms differ only in the passage. Each is a condition folder holding the text under test: a skill in `skills/<name>/`, or the text of `AGENTS.md` or `CLAUDE.md` as the folder's `AGENTS.md`. Where the passage is in a skill, that `AGENTS.md` is the same line in both arms, telling the agent to load the skill.

The arm with the passage is `--condition`. The arm without it is the `keep.baseline` of every case, written as its folder's bare name, so run from the folder that holds it:

```sh
<this skill's directory>/scripts/evals.sh prove --cases <case>,<case> --condition <arm with the passage> --runs <runs>
```

Pool at least two cases per passage, with one for each behaviour the passage protects.

- **A case is one decision**: a short situation where the passage should change the agent's next move, capped by `maxCalls` at about ten model calls, with a check on that move. It is a folder with `prompt.md` and a `fixture.json` that gives `repo`, `commit`, `maxCalls`, `checks` and `keep`, such as `"keep": { "baseline": "<arm without the passage>", "margin": 0.25, "by": "checks" }`. [Write a decision case](https://github.com/benfeather/skills/blob/master/evals/README.md#write-a-decision-case) describes the files; its `"baseline": "none"` and its "Prove a skill" recipe compare a whole skill with no skills, which is another comparison.
- **`"by": "checks"`** wherever a deterministic check can tell. It costs two runs an arm, a third in an arm whose check results differ, and no grader call.
- **`"by": "grader"`** only where none can, such as the quality of a spec. With `--orders one` and no asked checks it costs two runs an arm, four judgements and at most one summary.
- **Model, effort and grader**: the user's choice, then the project's `docs/agents/models.md`, then the cheapest that does the job well.

[`scripts/evals.sh`](scripts/evals.sh) runs `skill-evals` at the version these commands were written for, from any repository, and is the only way to run it: a `skill-evals` elsewhere on the machine may be another version. `prove` registers the cases and their runs before its first run, refuses an agent it can't seal, and is the only way to a verdict: `scorecard --pool` on a pool that isn't as registered is exploratory.

The grader's sides alternate and skill, CLI and model names are scrubbed, but the prompt and rubric pass through unchanged. Inspect the grader's inputs, which `grader-inputs` prints, for clues to which arm had the passage. If they reveal the arm, treat the proof as inconclusive.

Exclude a run where the transcript shows access to the other arm, sealed or not. Where the passage is in a skill, also exclude a run whose `activation.json` doesn't show that skill opened; text in `AGENTS.md` or `CLAUDE.md` is always loaded and never shows there. Treat any such exclusion as inconclusive.

## The cost is the user's

Tell the user the comparison's size first. Use `forecast`, which starts nothing, and name the calls it can't price: `forecast --proofs <n> --cases <n> --runs <dir>`, with `--graded <n>` for the cases a grader decides, for proofs, or `forecast --fixture <case> --runs <dir> --new-runs <n> --judgements <n>` for one case. Both price from the runs recorded in `<dir>`. Without approval, the most you may spend is one `run` of one case that its checks decide (`run --fixture <case> --condition <arm> --harness <harness> --runs <dir>`), in a runs directory apart from the proof's: a run in the proof's own directory can invalidate its registration. Get the user's yes to the maximum remaining runs and grader calls before starting them.

## Act on the verdict

Delete only on a registered cut verdict and a passing case without the passage for each protected behaviour. An inconclusive verdict leaves the passage in place, and further testing needs a fresh registered comparison, not more runs added after seeing results.

Report each new check with its failing output, each verdict with the model and effort it ran on, and each passage left untested with the case it lacks.

When the audit changed files, then load the `verify` skill before calling the work done.
