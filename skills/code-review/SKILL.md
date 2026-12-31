---
name: code-review
description: Reviews the diff from a fixed baseline against the repository's standards, Fowler's code smells and the issue or spec it implements. Use when asked to review a branch, a PR, uncommitted work or the changes since a commit.
---

# Code review

The reviewer reports and changes no files: whoever wrote the change fixes it.

An author defends its own work. If you wrote the change, hand the review to a fresh agent, on another model family when one is available. Its brief names this skill to load, the baseline, the spec, the standards files, what the change is for and what it leaves out on purpose. With no agent to hand to, review it yourself and say so in the report.

## The diff

The baseline is the commit, branch or tag you were given. With none, use the default branch and say so in the report.

```sh
git rev-parse --verify <baseline>
git diff --merge-base <baseline>
git ls-files --others --exclude-standard
git rev-parse HEAD
```

`git diff` leaves out untracked files, so read each one the third command lists. The last command gives the commit reviewed, which the report records so the check of the fixes can start from it.

## Two axes

Review each axis on its own, because a change can pass one and fail the other.

**Standards.** Load the `coding-standards` skill and read the standards the repository documents. Check the diff against those, then against Fowler's code smells (_Refactoring_, chapter 3). A documented standard overrides a smell. A smell is a judgement call: report one only where you can say what it costs in this change, and label it a judgement. Leave out what the project's formatter, linter or type checker enforces, since the gate reports those.

**Spec.** Use the issue or spec you were given, or else the issues the commit messages reference (`git log <baseline>..HEAD`), read from the tracker. Look for requirements that are missing or partly met, requirements implemented wrongly, and behaviour nobody asked for. With no spec to be found, skip this axis and say so in the report.

## Findings

A finding needs evidence: the line, quoted with its `file:line`, or a command you ran with its output. A spec finding also quotes the spec's line. Where running the code or a test would settle a doubt, run it. Leave out what you can't back this way. No findings is a valid result.

- **Severity.** Rank the findings in one list across both axes, so the worst is read first: _blocker_ for wrong behaviour, data loss, a security hole or an unmet requirement, _should fix_ for what will cost the next change, _minor_ for what is safe to leave.
- **Style.** Skip formatting, layout and matters of taste unless the choice hides a bug.
- **Out of scope.** A defect in code the change did not touch, or an improvement the spec did not ask for, goes under its own heading and is not this change's to fix. Fixing those is how a review grows the diff it was meant to check.
- **Fix.** Give each finding its axis and the smallest fix that resolves it.

The report opens with the baseline and the commit reviewed, and ends with a verdict for each axis and what you could not check.

## One review, one check

The author fixes each finding or dismisses it with a reason. Then check the fixes once, reading only what changed since the commit reviewed. Say whether each finding is resolved, whether each dismissal holds, and whether a fix introduced an error. Raise nothing new in code the fixes did not touch.

The review ends there. A finding that still stands goes to the user as an open item, not into another round: each further round finds something, and the change grows without converging.

Then load the `verify` skill.
