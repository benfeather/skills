---
name: testing
description: Writes and changes tests so that they catch real failures and the suite stays fast. Use when writing, changing, reviewing or deleting a test, deciding whether a test is worth keeping, or when a test run or CI is slow.
---

# Testing

## The keep bar

A test is committed only when it clears the keep bar: **breaking the behaviour fails it, and changing internals does not.**

- **Behaviour** is what a caller, a user or another system relies on. That includes what the code sends across a boundary and any value another party depends on, such as a status code or a file format: a test that pins one of those guards a contract.
- **Internals** are what the request leaves free: the wording of a message nobody parses, the order of an unordered result, a tuned constant, which helper does the work.
- The break it catches is one that types, lint and the existing tests would miss, and that someone would notice.

A proof is not automatically a test to keep. The failing test or script that proved a fix has done its job once it passes: commit it only if it clears the bar, and otherwise delete it and report what it showed. A change that ships with no new test is a normal outcome.

## Writing a test

- **Go through the interface callers use.** If the behaviour can't be reached there, the module needs a seam, such as a dependency passed in or a result returned where there was a side effect. That changes the production code's shape, so unless the task already covers it, confirm the seam with the user before writing the test, or report it when there is nobody to ask. To choose one, load the `codebase-design` skill.
- **Take the expected value from the request**: a literal, a worked example or the spec. A value computed the way the code computes it passes whatever the code does.
- **Add the case where it already belongs.** A new row in an existing table comes before a new test, and a new test before a new file. Test at the lowest layer that fails without the change, once.
- **Run the real code.** Replace only what a test can't run or control: the network, the clock, randomness, another process, the filesystem, a third-party service. Make the stand-in a working in-memory implementation typed against the real interface, so it stops compiling when the real one changes.
- **Write tests for new behaviour once its interface has settled.** Tests written before the code tend to pin the first design.
- **Pick the kind that fits.** Where the whole output is the contract, such as generated code, a file format or a command's printed output, use a golden test and review its diff. Where a rule holds for every input, use a property test.
- **Where the project has a mutation tool, run it on the changed code** and add a test for each surviving change a caller would notice.

## Keeping the suite fast

A slow suite gets skipped, so speed is a limit that a check holds: a per-test timeout in the runner's config, and a time limit on the hook's test step and on the CI job. Where the project has none, propose one in your report.

- A test waits on an event or steps a fake clock. A sleep, a polling loop, a retry or an assertion on elapsed time fails when the machine is busy.
- A layer that costs seconds to start, such as a browser or a game engine, is for what no lower layer can reach.
- When a limit trips or a run is slow, use the runner's own report of its slowest tests and remove the wasted work. Raising a limit, skipping a test or adding a retry is the user's decision.

Before calling the work done, load the `verify` skill.
