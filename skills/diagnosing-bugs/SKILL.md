---
name: diagnosing-bugs
description: Finds and fixes the cause of a bug or a performance regression, starting from a check that fails on the reported symptom. Use when existing behaviour is wrong, throwing, flaky or slower than it was, or when asked to diagnose or debug.
---

# Diagnosing bugs

The work is done when a check that failed on the reported symptom passes, you can say where the system first went wrong and what evidence shows it, and the diff holds nothing temporary.

## Reproduce before you theorise

Before you form a theory or change production code, get one command that fails on the symptom the user reported, and run it. Without it you cannot tell a fix from a coincidence, and a check that fails on a nearby fault leads you to fix a different bug. Once the command exists, load the `testing` skill and follow it for how the check is written and whether it is kept.

- **A performance regression**: the check is a measurement. Load the `verify` skill before the first one and measure as it says for a performance number. Repeat it until you know its noise, record it before the change, and accept a fix only when the measurement after improves by more than the noise.
- **An intermittent failure**: raise the failure rate (repeat the trigger, add load, narrow the timing) and record the rate. A fix is shown by repeating under the same conditions until an all-pass result would be unlikely at the old rate.
- **A known good and a known bad commit**: `git bisect start <bad> <good>`, then `git bisect run <command>`. The command exits 0 for good, 125 for a commit it cannot test, and any other code from 1 to 127 for bad. Finish with `git bisect reset`.
- **Only a person can trigger it**: copy and edit [assets/hitl-loop.template.sh](assets/hitl-loop.template.sh), ask the user to run it in their terminal, and work from the `Captured` block they paste back.

If you cannot reproduce it, stop there. Tell the user what you tried, and ask for access to an environment where it happens, a redacted captured artifact (a log, a HAR file, a core dump), or their permission to add temporary instrumentation where it happens.

Then cut the case down until every part left is needed for the failure. Fewer parts leave fewer suspects, and the small case is the candidate regression test.

Logs, traces and HAR files carry tokens and auth headers. Replace each secret with `<REDACTED>` before you quote one, and quote only the lines that carry the signal.

## Fix the cause

Before you patch, say what your suspected cause predicts and check it with a targeted probe, so the fix rests on evidence and not on a guess that happened to turn the check green.

Fix the place where the system first went wrong, which is often not where the failure surfaced. When the bad state should never exist, a guard, a retry or a clamp at the symptom hides the bug and leaves the state for other code to meet. Search for the same fault elsewhere: fix the copies that are the same defect, and report the ones that would widen the change beyond the reported bug.

Undo a fix that did not make the check pass before you try another, because stacked fixes hide which change mattered. When two fixes have failed and you cannot name an experiment that would narrow the cause, or the evidence contradicts the report, stop and tell the user: the check, what you ruled out and how, and what you would look at next.

Give all temporary logs the same distinctive prefix, so a single search finds them all for removal.

When the fault is in a third-party dependency, load the `contribute` skill.

## Finish

Rerun the check on the original case as well as the reduced one.

Keep the reduced case as a regression test or remove it, as the `testing` skill says.

Then load the `verify` skill.
