---
name: no-prose
description: Audits existing agent instructions. Moves rules a check can enforce into code, types, lints or tests, and tests blind which other passages can go. Use when asked to audit, prune or shrink AGENTS.md, CLAUDE.md, skills or rules.
compatibility: The comparison needs Bun, to run `@benfeather/skill-evals`, and a credential for each agent CLI it drives.
---

# No prose

Audit the instruction text the user names, or else the repository's `AGENTS.md`, `CLAUDE.md`, skills and rules. Asked only to audit, report how each passage sorts and change nothing.

A passage stays because removing it measurably hurts, not because it sounds useful. In a blinded eval, overspecified rules scored below no text at all, so deletion is a real candidate for every passage.

## Sort each passage

- **It restates** what the code, the config or an existing check already shows. Delete it.
- **A check could enforce it.** Build the strongest check that fits, in the order the `writing-for-agents` skill gives. Show the check fail on a violation, then delete the line in the same change. A check you only sketched, or one for code outside your scope, deletes nothing: propose it in your report.
- **It asks for judgement** no check can make. Compare it, as below.

## Name the case before cutting

Text that no case covers is untested, not dead: one project cut instructions no eval case exercised and lost the behaviour they carried. So a judgement passage, above all one guarding a rare or costly failure, stays until a case that exercises it passes without it.

## Compare two arms

The arms differ only in the passage: the text as it is, and the text without it.

- **A case is one decision**: a short situation where the passage should change the agent's next move, capped at about ten model calls, with a check on that move. Add cases that pass without the passage, to catch one that does harm.
- **Checks decide.** Use a blind judge only where no deterministic check can tell, such as the quality of a spec.
- **Two runs of each case per arm**, a third only where the two disagree, and one pooled verdict over the cases.
- **Register the keep rule and the stopping rule before any run**, so neither can be tuned to the results.
- **Run on the model and effort the text ships to.** One rule passed every run on one model and none on a smaller one.

Run it with `skill-evals` through [`scripts/evals.sh`](scripts/evals.sh), from any repository: `--help` lists its commands, `scorecard --pool` gives the pooled verdict, and the tool's [README](https://github.com/benfeather/agent-tools/blob/master/packages/evals/README.md) defines fixtures, conditions and the `keep` rule. Where the installed version cannot do one of the points above, tell the user what the comparison uses in its place before running it.

The judge never learns which arm had the passage: `scorecard` shows it the two results as A and B, with condition, skill and model names stripped and the sides alternated. Judging any other way, do the same.

A run tested nothing when the arm with the passage never opened its file (`activation.json` lists the skill files opened), or when `run.json` says it was unsealed and its transcript shows a look at the other arm.

## The cost is the user's

Before running, tell the user the comparison's size: cases, arms, runs of each, and judgements. `forecast` prices it once the fixture has recorded runs. One run of one case, to prove the case and its check work, needs no approval. Anything larger waits for the user's yes to that size.

## Act on the verdict

Apply the registered rule as written: delete each passage whose removal did not hurt. No verdict is not a keep: the user chooses between more runs and leaving the passage untested.

Report each new check with its failing output, each verdict with the model and effort it ran on, and each passage left untested with the case it lacks.

When the audit changed files, then load the `verify` skill before calling the work done.
