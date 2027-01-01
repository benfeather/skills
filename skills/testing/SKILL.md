---
name: testing
description: Writes and changes tests so that they catch real failures and the suite stays fast. Use when writing, changing, reviewing or deleting a test, deciding whether a test is worth keeping, or when the test suite or CI is slow.
---

# Testing

## The keep bar

Commit a test only when it clears the keep bar: **breaking the behaviour fails it, and changing internals does not.**

- **Behaviour** is what callers, users or other systems rely on, including a contract the request leaves unstated, such as a status code or a file format another party reads.
- **Internals** are the choices you can change without breaking those obligations: the wording of a message nobody parses, the order of an unordered result, a tuned constant, which helper does the work.

To decide, name a realistic regression that types, lint and the existing tests would miss, and what it would cost a caller. A test with no such regression stays out.

The failing test or script that reproduced a bug or proved a fix has done its job once it passes. Commit it if it clears the bar; otherwise delete it and report what it showed.

## Writing a test

Test new behaviour through the interface its callers use, once that interface has settled. If the test needs a new seam in production code, load the `codebase-design` skill and add it. Ask the user first only where the seam would change a published interface or behaviour they would notice.

Derive the expected result independently of the code, from the contract. Use a reviewed golden file where the whole output matters, and a property test for an invariant.

Extend an existing table of cases before adding a test. Cover each regression once, at the cheapest layer that exposes it. Fake only a boundary the test cannot control, and where a fake reproduces behaviour, check it against the real implementation.

Where the project has a mutation testing tool, run it on the changed code, and cover the survivors a caller would notice with the fewest cases that clear the bar.

## Keeping CI fast

Measure the affected suite before and after your change. Wait on an event or advance a fake clock, not on real time.

When you configure test runs, cap the workers and set time budgets that a check enforces, for tests and their setup, for hooks and for CI. Where that configuration is outside the task, report the limits that are missing.

Where the suite is slow, read the runner's own report of its slowest tests and remove the wasted work before changing a limit. Raising a limit, skipping a test or adding a retry weakens the suite, so each waits for the user's yes.

Before calling the work done, load the `verify` skill.
