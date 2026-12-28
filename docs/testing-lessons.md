# Testing: lessons from the people who do it best

Research for the `testing` skill, read on 28 December 2026. Each lesson names its source. The last section says what the skill takes from them.

## T3 Code (Theo Browne)

A large monorepo (server, web, desktop, mobile) whose last eight CI runs on `main` took one to two minutes each, with every job capped at ten. Sources: [`docs/internals/15_testing.md`](https://github.com/pingdotgg/t3code/blob/main/docs/internals/15_testing.md), [`AGENTS.md`](https://github.com/pingdotgg/t3code/blob/main/AGENTS.md), [`ci.yml`](https://github.com/pingdotgg/t3code/blob/main/.github/workflows/ci.yml), [`check-changed.ts`](https://github.com/pingdotgg/t3code/blob/main/scripts/check-changed.ts), [`workerLimit.ts`](https://github.com/pingdotgg/t3code/blob/main/packages/shared/src/testing/workerLimit.ts), [`testing-strategy.md`](https://github.com/pingdotgg/t3code/blob/main/docs/orchestration-v2/testing-strategy.md).

- **Proof is not a permanent test.** Every fix needs proof in the PR. A test is committed only when it clears a keep bar: it catches a realistic regression that types, schemas, lint and existing tests miss, and either users would hit it or it guards a high-consequence area (data loss, security, migrations). "Tests kept: none" is a normal outcome.
- **A list of what to leave out.** What types already guarantee, trivial logic, smoke runs, mirrors of a mock's calls, exotic edges, cosmetic tweaks, and table rows that take the same branch as a kept row.
- **Extend before you add.** A new case is a row in an existing table before it is a new test, and almost never a new file.
- **One layer.** Test at the lowest layer that fails without the change. Do not repeat the case in each wrapper above it.
- **Expensive layers need a reason.** A browser test spends seconds loading before its first assertion; a unit test takes milliseconds. Logic gets pulled out of the component and tested beside it.
- **A test that needs a timeout to pass is wrong.** No sleeps, polling loops, wall-clock deltas, per-test timeouts or retries. Tests step a test clock, or await the event that marks the milestone. Five lint rules enforce this, so it is not left to prose.
- **Doubles only at true boundaries.** Process, network, clock, ids and filesystem are faked; the core runs for real. A few high-value integration tests through the real path beat many unit tests that mock the behaviour away.
- **Locally, run what the change touches.** `check:changed` runs the tests beside the changed files and the checks of the affected packages. Agents are told not to run the whole suite: CI owns it.
- **CI runs what the change can break.** A job maps changed files to packages and their dependents and skips the rest, failing open when it can't tell. Suites are sharded.
- **Every job has a time limit, and so does every local step.** `timeout-minutes: 10` on each CI job. A local step past its timeout is killed with its process group and reported as `TIMEOUT`.
- **Workers are capped.** At 16 cores or more the test runner gets 8 workers, because a worker per core uses 2.5 times the memory and agents test in several worktrees at once.
- **Slowness is fixed by finding the wasted work.** A fork cut its CI by finding tests that ran twice, a database synced to disk 5,040 times in one test, and one constant that loaded 491 modules on every poll ([PR](https://github.com/HaukeSchnau/t3code/pull/366)). No limit was raised and no test was skipped.

## Lauren Tan

Sources: [All Code Is Slop (Except Mine)](https://ai.engineer/code/2026/talks/lauren-tan), [Loops You Can Trust](https://x.com/poteto/article/2069824386283319343), [pstack](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/SKILL.md).

- **Tests are the second line.** First remove the mistake with design and types, so no test is needed. Then a lint, then a test, then runtime proof. Prose is last.
- **Test behaviour, not implementation.** "Assert what the code's users can observe, so the test fails when that behaviour breaks and keeps passing when only the internals change."
- **Useless tests are the agent's habit.** Tautological tests are her named pet peeve.
- **Show the work.** A fix comes with the failing test and the passing test, or the trace, or the before and after.
- **Stronger kinds of test where they fit.** Property-based tests, fuzzing, and expect tests (print the output, capture it in the test) that make behaviour legible, as compilers do with fixtures.

## Matt Pocock

Sources: [`tdd`](https://github.com/mattpocock/skills/blob/main/skills/engineering/tdd/SKILL.md), [`codebase-design`](https://github.com/mattpocock/skills/blob/main/docs/engineering/codebase-design.md), [interface design](https://github.com/mattpocock/skills/blob/main/skills/engineering/tdd/interface-design.md), [Fixing the PR Bottleneck](https://ai.engineer/talks/LlgiOCmFG_w-fixing-pr-bottleneck).

- **The interface is the test surface.** A deep module puts much behaviour behind a small interface, and callers and tests cross the same seam. Wanting to test past the interface means the module is the wrong shape.
- **Three ways to make an interface testable.** Accept dependencies instead of creating them. Return results instead of producing side effects. Keep the surface small: fewer methods mean fewer tests, fewer parameters mean simpler setup.
- **Creating the interface is not enough.** The agent has to be told to test through it, or its tests still reach inside.
- **Three anti-patterns.** Coupled to the implementation (breaks on a rename). Tautological (the expected value is computed the way the code computes it; it must come from a literal, a worked example or the spec). Written in bulk before the code (tests of imagined behaviour).
- **Mocks at system boundaries only.** Never mock your own modules.

## Time budgets

Sources: [Vitest config](https://vitest.dev/config/), [Test Suite Speed](https://vibecodingclub.co/blog/test-suite-three-time-budgets), [a per-test budget on CI](https://github.com/cofade/open-garden-planner/issues/1059), [a timing test that fails only under load](https://www.playpark.co.jp/blog/vitest-runtime-test-own-ci-job).

- **Measure before changing anything.** Vitest prints each phase's time, marks tests over `slowTestThreshold`, and lists each test with `--reporter=verbose`.
- **A budget per place.** Seconds while working, about a minute before a push, ten minutes for CI on a pull request. Past its budget a check gets skipped.
- **The budget is a failure, not a warning.** A per-test ceiling in the runner's config (`testTimeout`), a time limit on the hook's command, and `timeout-minutes` on the CI job.
- **Per-test time is the stable signal.** Total run time varies by half with the runner; one test against a wide budget does not.
- **A test that asserts on elapsed time fails under load.** It competes for cores with whatever runs beside it. Count work instead, or run it alone.

## What our own runs showed

- Tests written after the code held for a second right version in 7 of 12 runs; written first, in 1 of 12. Bugs caught and cost were the same (#332).
- The `coding-standards` skill's two checks (a test names the bug that turns it red; a harmless edit leaves it green) were the only test rules that moved a check in the first cohort (#306).
- No skill text got tests to catch the edge-case bugs (#347).
- Suite time passed its bound under every condition on every task, so no task yet tempts a slow test.

## What the skill takes from this

1. **What a good test is**: it fails when behaviour a caller relies on breaks, and only then; its expected value comes from the request, not from the code; it is kept only if it would catch a regression that types and lint miss.
2. **Where it goes**: through the interface of a deep module, at one layer, as a row in an existing table before a new test.
3. **How to shape the module so that is easy**: dependencies passed in, results returned, a small surface, fakes only for the clock, randomness, network, process and disk.
4. **Speed as a rule with teeth**: no real waiting; measure the suite; a per-test ceiling in the runner's config; a time limit in the hook and on the CI job; capped workers; the working loop runs the affected tests and CI runs the suite.
5. **Enforcement in tools before prose**: the limits live in config the skill ships as assets, and lints ban waits, so the skill's text stays short.
