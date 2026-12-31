---
name: no-comments
description: Audits a diff's comments, removing the redundant, stale and misleading and keeping those that state a constraint the code can't show. Use when a ticket's change is ready for code review, or when asked to clean up, trim or audit comments.
---

# No comments

Audit a finished change's comments against the rule the `coding-standards` skill gives for writing one: a comment states only a constraint the code can't show.

## Scope

The diff or files the user names. Otherwise the branch's changes since its merge base with the default branch, uncommitted work included.

Judge the comments the diff adds or edits, and the existing comments beside code it changed, since the change may have made them false. Leave every other comment as it is.

Not this skill's to remove: licence headers, generated-file markers, lint and type directives, and doc comments on a public API.

## Remove

- **Redundant**: it restates the code, narrates the change or its history, or is commented-out code.
- **Stale or misleading**: it says something the code doesn't do. First find which of the two is wrong. When the comment is right, the code has a bug: keep the comment and report it.

## Keep

Keep a comment when someone would likely break something without it: an invariant another file relies on, a race or an ordering requirement, a security check, a quirk of a platform, vendor or protocol. Trim it to the constraint and its reason.

When you can't tell from the surrounding code whether a comment's claim is true, read the commit that introduced it before you decide: `git log -S '<comment text>'`, or `git log -L :<symbol>:<file>` for the code it sits on. If it is still unclear, keep the comment and list it in the report, because a deleted constraint costs more than a spare line.

## Encode

Where a kept comment states a constraint a check could hold (a type, an assertion, a lint, a test), write the check and delete the comment. Do this when the check fits in the files the change already touches and leaves the behaviour of working code as it is. Otherwise keep the comment and propose the check in the report.

An audit doesn't stop the same comments coming back. When the diff shows a kind of comment the project's linter could reject, propose that rule in the report too.

## Finish

Change only comments and the checks that replace them, then run the project's checks.

Report each comment kept in doubt, each comment that contradicted its code, each check added and each check proposed.

When this audit is a step in a ticket's or a spec's workflow, then load the `code-review` skill. When the user asked only for the comments, stop at the report.
