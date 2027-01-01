---
name: testing
description: Writes and changes tests so that they catch real failures and the suite stays fast. Use when writing, changing, reviewing or deleting a test, deciding whether a test is worth keeping, or when the test suite or CI is slow.
---

# Testing

A suite earns its run time. Every test costs seconds on each run, on this machine and in CI, so the suite stays small, fast and free of noise.

Read [references/ci.md](references/ci.md) before changing CI, a test runner's configuration or how a suite is split.

## What to keep

Prove every fix, with a reproduction, a temporary test or a before-and-after capture, and say in the handoff what proved it. A narrow fix can ship with no new test.

Commit a test, or a row in a table of cases, only when both hold:

1. Breaking the behaviour fails it and changing internals does not, and types, lint and the existing tests would miss that break.
2. A user would hit the break and the user would stop other work to fix it, or it guards security, permissions, secrets, data integrity, a migration, a protocol or a documented performance budget.

Proof alone covers a change to wording, ordering, layout, a threshold or a tuned value. Leave out tests that repeat what a type guarantees, mirror a mock's calls, check a trivial wrapper, smoke-test, assert on copy or styling, or repeat a branch another row covers.

Delete a temporary test before committing unless it clears the bar, and report what it showed. Deleting or trimming a test that fails the bar is part of the work where your change touches it.

## Where it goes

- Extend an existing case or table before adding a test, at the lowest layer that exposes the break. One bug rarely needs a new file.
- A browser or end-to-end test is for what needs the real thing. Each such file pays a startup cost of seconds, so the logic it would exercise gets a unit test beside the code.
- Fake only a boundary the test cannot control.
- Watch what a test file imports: one heavy module slows every file that loads it. Stub it without importing it.
- If a test needs a new seam in production code, load the `codebase-design` skill.

## Waiting and time

Wait on the event, the promise or the queue, and advance a fake clock. Do not poll, sleep, assert on elapsed time, add a retry or set a per-test timeout: each hides a slow or flaky test. A skipped test carries a comment naming the issue that tracks it.

Raising a limit, skipping a test or adding a retry weakens the suite, so each waits for the user's yes.

## Running tests

Run the tests your change can affect, the narrowest first, and leave the whole suite to the gate. Cap the workers so a run leaves the machine usable by the other agents on it. When a suite is slow, read the runner's own report of its slowest files and remove the wasted work before touching a limit.

When you review, ask for a test only by naming the realistic break it would catch and why the existing checks miss it.

Before calling the work done, load the `verify` skill.
