---
name: verify
description: Proves each claim about finished work on the real artifact and writes the handoff the user tests from. Use before work is called done or handed off, to prove something works, to vet a performance number, or to build a project's verification harness.
compatibility: scripts/ab.py needs Python 3.10 or later.
---

# Verify

Work is done when each claim about it has been observed to hold, and the user can test the result from your handoff.

## Claims

A claim is one thing the change promises, in a sentence the user would recognise. Take the claims from the spec or ticket, which say how each is observed and what result shows it. Where there is none, write one for each behaviour the request asked for.

## Evidence

Evidence is what you observed yourself, in this session, on the real artifact, through the path a user takes: the page in a browser, the drawn frame of the running game, the installed command, the client a user loads after a deploy. A passing build, a test that never reaches the changed path, cached output and another agent's report are not evidence that the behaviour holds.

- **See a regression check fail.** A check meant to catch a regression runs first on the base, or on a deliberately broken variant, and fails there on the observation it promises: a missing command or a build error is not that failure. A check that has never failed may be unable to. A measurement, or an invariant that held before the change, needs no deliberate break.
- **Make it rerun without an agent.** A proof is one command, or steps a person can follow, that gives the same observation again.
- **Doubt the observation first.** When a result surprises you, rule out a stale build, the wrong instance and the wrong file before you doubt the code.
- **Leave judgement to the user.** Feel, look, sound and pacing are theirs to judge. Measure what can be measured and ask the rest in the handoff.

If the project has `docs/agents/verify.md`, read it before driving the app: it is the project's harness, with how to launch, check, drive and clean up the app and a recipe per feature. Without one, drive the path the change affects. When a recipe that path needs fails because the app moved on, repair that recipe and no other. In a Godot or Blender project, load the `godot` or `blender` skill as well: its verification rules come first.

Read a reference when a claim calls for it:

- [references/harness.md](references/harness.md): the user asks for a project's harness to be built or brought back in line with the app.
- [references/benchmark.md](references/benchmark.md): a claim is a performance number, or the task is to move one number over repeated attempts.
- [references/formal.md](references/formal.md): a claim is a promise that tests reach poorly, such as event order, retries, a state machine, a parser or unsafe code.

## What to commit

A proof is not a permanent test, and a suite that keeps every proof fills with one-off guards. Commit a test only when it clears the keep bar in the `testing` skill: breaking the behaviour fails it, and changing internals does not. A helper that later proofs will reuse goes in the project's harness. Delete every other repro and probe script once the handoff holds what you observed and how to see it again.

## The handoff

End on the handoff: the user tests from it. Keep these parts in this order, and leave out a part with nothing in it.

```markdown
**Try it:** <the command or steps from a clean checkout to the change: what to open, what to press, where to look>

**Claims:**

- Failed: <claim>: <what you observed instead>. Rerun: `<command>`, or <steps>.
- Not checked: <claim>, because <what you could not reach or run>.
- <claim>: <what you observed>. Rerun: `<command>`, or <steps>.

**Yours to judge:**

- <question>, at <where to look>, compared with <what to compare it to>.
```

- Every claim and acceptance criterion in scope appears exactly once, with the failed and the unchecked first. A gate or a performance budget that is an acceptance criterion is a claim like any other.
- With a failed or an unchecked claim, do not report the work as done: say which claims are left.
- Word each claim as what the user sees or can do, not as files and functions.
- A rerun command works from the checkout as you leave it. Where the proof was a script you deleted, give the steps. A claim whose rerun is the **Try it** steps says so and does not repeat them.
- When you report to an orchestrator and not to the user, put the claim lines in your report. The agent that ends the run writes the handoff.
