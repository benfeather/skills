---
name: verify
description: Proves each claim about finished work on the real artifact and writes the handoff the user tests from. Use before calling work done, when asked to prove something works, to vet a performance number, or to build a project's verification harness.
compatibility: scripts/ab.py needs Python 3.10 or later.
---

# Verify

Work is done when each claim about it has been observed to hold, and the user can test the result from your handoff.

## Claims

A claim is one thing the change promises, in a sentence the user would recognise. Take the claims from the spec or ticket, which say how each is observed and what result shows it. Where there is none, write one for each behaviour the request asked for.

## Evidence

Evidence is what you observed yourself, in this session, on the real artifact, through the path a user takes: the page in a browser, the drawn frame of the running game, the installed command, the client a user loads after a deploy. A passing build, a test that never reaches the changed path, cached output and another agent's report are not evidence that the behaviour holds.

- **See the check fail.** Run it on the base, or on a deliberately broken variant, and watch it fail before it passes on the change. A check that has never failed may be unable to.
- **Make it rerun without an agent.** A proof is one command, or steps a person can follow, that gives the same observation again.
- **Doubt the observation first.** When a result surprises you, rule out a stale build, the wrong instance and the wrong file before you doubt the code.
- **Leave judgement to the user.** Feel, look, sound and pacing are theirs to judge. Measure what can be measured and ask the rest in the handoff.

If the project has `docs/agents/verify.md`, read it before driving the app: it is the project's harness, with how to launch, check, drive and clean up the app and a recipe per feature. In a Godot or Blender project, load the `godot` or `blender` skill as well: its verification rules come first.

Read a reference when a claim calls for it:

- [references/harness.md](references/harness.md): a claim needs the running app and the project has no harness, or a recipe fails because the app moved on.
- [references/benchmark.md](references/benchmark.md): a claim is a performance number, or the task is to move one number over repeated attempts.
- [references/formal.md](references/formal.md): a claim is a promise that tests reach poorly, such as event order, retries, a state machine, a parser or unsafe code.

## What to commit

A proof is not a permanent test, and a suite that keeps every proof fills with one-off guards. Commit a test only when it clears the keep bar in the `testing` skill: breaking the behaviour fails it, and changing internals does not. A helper that later proofs will reuse goes in the project's harness. Delete every other repro and probe script once the handoff holds what you observed and how to see it again.

## The handoff

End on the handoff. It is the last thing the user reads, and they test from it, so keep these parts in this order: each claim's evidence is then in the same place every time. A one-claim change is a few lines, and a part with nothing in it is left out.

```markdown
**Try it:** <the command or steps from a clean checkout to the change: what to open, what to press, where to look>

**Claims:**

- <claim>: <what you observed>. Rerun: `<command>`, or <steps>.
- Not verified: <claim>, because <reason>.

**Yours to judge:**

- <question>, at <where to look>, compared with <what to compare it to>.
```

- Word each claim as what the user sees or can do, not as files and functions.
- A rerun command works from the checkout as you leave it. Where the proof was a script you deleted, give the steps.
- Ask what is the user's to judge as a question pinned to a place: "Does the jump hang too long at its peak on the third platform?"
- When you report to an orchestrator and not to the user, put the claim lines in your report. The agent that ends the run writes the handoff.
