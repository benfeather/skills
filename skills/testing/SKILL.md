---
name: testing
description: Writes and changes tests so that they catch real failures and the suite stays fast. Use when writing, changing, reviewing or deleting a test, deciding whether a test is worth keeping, or when the test suite or CI is slow.
---

# Testing

Commit a test only when breaking the behaviour fails it and changing internals does not. Behaviour is what callers, users or other systems rely on, including a contract the request leaves unstated, such as a status code or a file format another party reads. To decide, name a realistic regression that types, lint and the existing tests would miss. A test with no such regression stays out.

- The test or script that reproduced a bug is deleted once it passes, unless it clears that bar. Report what it showed.
- Extend an existing table of cases before adding a test, and cover each regression once, at the cheapest layer that exposes it.
- Fake only a boundary the test cannot control.
- Wait on an event or advance a fake clock, not on real time.
- Where the project has a mutation testing tool, run it on the changed code.
- When you configure test runs, cap the workers and set time budgets that a check enforces.
- Raising a limit, skipping a test or adding a retry weakens the suite, so each waits for the user's yes.
- If a test needs a new seam in production code, load the `codebase-design` skill.

Before calling the work done, load the `verify` skill.
