---
name: code-review
description: Reviews a diff from a fixed baseline against the repository's standards, Fowler's code smells and the issue or spec it implements. Use when asked to review or look over a branch, PR, commit or uncommitted work, or whether a change is ready to merge.
compatibility: Requires Git.
---

# Code review

The reviewer reports and changes no files: whoever wrote the change fixes it.

If you wrote the change, hand the review to a fresh agent, at a workflow's review step too. Pick its model in this order: the user's stated choice, the project's `docs/agents/models.md`, then the cheapest model and effort that does the task well, on another model family than yours when one is available. Its brief names this skill to load, the target, the baseline, the spec, the standards files, what the change is for and what it leaves out on purpose. With no agent to hand to, review it yourself and say in the report that no independent review was available.

## The diff

Settle two things before reading anything: the **target**, the change under review, and the **baseline** it is compared with.

- **A branch, PR or commit.** The baseline is the one you were given, or else the default branch for a branch, its base for a PR, and its parent (`<commit>^`) for a commit; say which in the report. Resolve a PR to its base and head commits first: on GitHub, `gh pr view <pr> --json baseRefOid,headRefOid`, fetching the head when it isn't local. Resolve both to commits and diff them, whichever branch is checked out:

  ```sh
  git rev-parse --verify '<baseline>^{commit}'
  git rev-parse --verify '<target>^{commit}'
  git diff <baseline>...<target>
  ```

- **Uncommitted work.** The baseline is the one you were given, or else `HEAD`. `git diff` leaves out untracked files, so read each one the second command lists:

  ```sh
  git diff <baseline>
  git ls-files --others --exclude-standard
  ```

- **A checked-out target with uncommitted or untracked files.** They are in the review unless the user limited it to commits. Use the second form, with `git merge-base <baseline> HEAD` as its baseline.

The report records the baseline and the target as commit ids. Uncommitted work has no id, so record what you read: save `git diff <baseline>` and a copy of each untracked file to a folder outside the repository, and name its path.

## Two axes

Review each axis on its own, because a change can pass one and fail the other.

**Standards.** Load the `coding-standards` skill and read the standards the repository documents. Check the diff against those, then against the smells in [references/smells.md](references/smells.md), which you read for this axis. A documented standard overrides a smell. Leave out what the project's formatter, linter or type checker enforces, since the gate reports those.

**Spec.** Use the issue or spec you were given. With none, use a spec in the repository that plainly matches the change, or the issues its commit messages reference, read from the tracker; ask only when plausible sources conflict. Account for each claim or requirement in turn, whatever the standards axis found: met, partly met, missing, or implemented wrongly, and then any behaviour nobody asked for. With no spec to be found, skip this axis and say so in the report.

## Findings

A finding needs evidence: the line, quoted with its `file:line`, or a command you ran with its output. A spec finding also quotes the spec's line. Where running the code or a test would settle a doubt, run it. Leave out what you can't back this way. No findings is a valid result.

- **Severity.** Rank the findings in one list across both axes, so the worst is read first: _blocker_ for wrong behaviour, data loss, a security hole or an unmet requirement, _should fix_ for what will cost the next change, _minor_ for what is safe to leave. Only a blocker makes a change not ready to merge: a missing test or an unstated assumption is one only when it lets through wrong behaviour that a user of this change can reach.
- **Style.** Skip formatting, layout and matters of taste unless the choice hides a bug.
- **Out of scope.** A defect in code the change did not touch, or an improvement the spec did not ask for, goes under its own heading for information. It is not this change's to fix, and nobody need answer it.
- **Fix.** Give each finding its axis and the smallest fix that resolves it.

The report opens with the baseline and the target, and ends with a verdict for each axis and what you could not check.

## One review, one check

The author fixes each in-scope finding or dismisses it with a reason. Then the fixes are checked once, by a reviewer given the first report and told this is the only check. It reads what changed since the recorded target: the new commits, or for uncommitted work the difference from the saved copy. It says whether each finding is resolved, whether each dismissal holds, and whether a fix introduced an error, and raises nothing new in code the fixes did not touch.

The review ends there. A finding that still stands goes to the user as an open item, not into another round.

The reviewer stops after reporting. Verifying the finished work is the author's next step, with the `verify` skill.
