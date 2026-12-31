# Formal checks

A test checks the cases someone wrote. A formal check covers every case in a stated scope: every order of steps in a model, every input up to a bound, or every input. A pass covers that model or bound, not the whole system, so report the bounds with the result.

## Add a check

- **Target.** Start where the user pointed. Otherwise take the strongest promise whose break harms users and that tests reach least, not the one easiest to check.
- **Tool.** The question picks it, at the lowest cost that answers it. Whether events can happen in a bad order suits a model checker over a small model of the design, TLA+ by default. Whether the code holds for every input suits a verifier that runs on the code itself. Where no verifier runs on the language, test the real code with generated inputs, not a hand-written model of it. Prefer a tool the project's developers can install.
- **True to the code.** Each part of a model points to code a reviewer can open, with names from the repo, and one indivisible step in the code is one step in the model.
- **See it fail.** Break what the check runs on, the way the property guards against, such as dropping a check or reordering two steps, and watch the check fail. A model runs apart from the implementation, so break the model; where the check runs on the code, break the code.
- **Findings stay findings.** When the code as it stands breaks the property, report the counterexample as steps in the code's own words. Keep the property as strong as the code's promise, and change product code only when the user asks.
- **Record it** in the project's harness, `docs/agents/verify.md`, under `## Formal checks`: the property and the harm in a sentence each, the code it covers, its bounds and assumptions, one command that reruns it with a pinned tool version, and the sync commit, which is the commit at which you confirmed the check describes the code.

## Bring a check back in line

When covered code changes without a recheck, the check can keep passing on a description of code that is gone, and that pass looks like a proof.

1. Run the check as it stands and record the result.
2. Read every change to the covered code since the sync commit. Follow renamed, split and moved functions, and new code that writes the guarded state. Judge each change against the model, not its commit message.
3. Update the model from the code before you rerun it. Change the property only where docs, tests or a commit message show the promise changed on purpose, and cite that. Report any bound you lowered.
4. Rerun, then break the updated model, or the new code where the check runs on the code, to confirm the check can still fail. On a failure, replay the counterexample against the real code: a step the code cannot take means the model is wrong, and a run the code can take is a bug.
5. Move the sync commit to the commit you checked. Commit changes to the verification apart from any product fix.

Give each check one outcome: in sync, updated, bug, or blocked with the reason. When a check passed before your update and fails after it, say that the earlier pass was on a stale description.
