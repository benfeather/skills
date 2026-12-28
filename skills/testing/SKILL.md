---
name: testing
description: What a good test is, how to shape a module so testing it is easy, and the limits that keep a suite fast. Load before writing or changing a test, or changing how tests run in a config, a hook or CI.
---

# Testing

Write the tests once the code works. In our runs, tests written first were far likelier to break when the code changed and its behaviour did not.

## A good test

A good test fails when behaviour a caller relies on breaks, and only then. Keep a test that passes both checks, and delete one that fails either:

- **Red check**: name the bug a caller would notice that turns it red, and that types and lint would miss.
- **Edit check**: a harmless edit (a renamed private function, a new list item, a retuned constant) leaves it green.

So:

- Leave free what the request leaves free, such as a message's wording.
- Take each expected value from the request or a worked example, not from the code's own arithmetic.
- Build inputs and expectations from a constant by its name, or assert a relation (`slower < faster`), so a retuned limit moves the test with it.

## Where it goes

- Test through the interface of a **deep module**, one that hides much behaviour behind few functions. A test that has to reach past the interface shows the module has the wrong shape: reshape it.
- Test each behaviour at one layer, the lowest where the bug would show.
- Add a row to an existing table before a new test, and a new test before a new file.

## A module that is easy to test

- It takes its dependencies as arguments, and returns its result instead of changing something elsewhere.
- It has few functions with few parameters: each one is more to set up and more to test.
- Only the clock, randomness, network, processes and disk are faked, each by one shared in-memory stand-in. Your own modules run for real.

To design or reshape one, load `codebase-design`.

## Speed

Slow tests idle every agent that waits on them and pin the machine for the rest.

- Step a fake clock instead of waiting, and do costly setup (a server, a database, an engine) once per file.
- While working, run only the tests your change reaches: `vitest run --changed`, `godot-cli test --changed`.
- Before you finish, time the whole suite and list its slowest tests with [slowest_tests.py](assets/slowest_tests.py), which reads the JUnit file of `vitest run --reporter=junit --outputFile=<file>` or the one `godot-cli test` names. Report the suite's time without and with your change. If your change slowed it, fix that first.
- Each place that already runs tests has its limit. Add a missing one as part of your change, asked or not:

| Place                  | Limit                                            | Copy from                                                                            |
| ---------------------- | ------------------------------------------------ | ------------------------------------------------------------------------------------ |
| The runner's config    | 1 s a test, a slow-test report, a cap on workers | [vitest.config.ts](assets/vitest.config.ts), [godot-cli.json](assets/godot-cli.json) |
| Pre-commit hook        | 10 s, on the tests the change reaches            | [test_limit.sh](assets/test_limit.sh)                                                |
| Pre-push hook          | 60 s                                             | [test_limit.sh](assets/test_limit.sh)                                                |
| CI job that runs tests | `timeout-minutes: 10`                            | [ci.yml](assets/ci.yml)                                                              |

When a limit trips, find the wasted work: a real wait, setup repeated for each test, a suite that runs twice, too many workers. Keep the limit, the test and a single attempt: a raised limit, a skip or a retry hides the waste.
