---
name: audit-comments
description: Audits a diff's comments, removing the redundant, stale and misleading and keeping those that state what the code can't show. Use when a change is ready for code review, or asked to audit, clean up or strip comments, or told code is over-commented.
---

# Audit comments

Audit a finished change's comments against one rule: a comment states only a constraint the code can't show.

## Scope

The diff or files the user names. Otherwise the branch's changes since its merge base with the default branch, uncommitted work included.

List the comments with `python3 <this skill's directory>/scripts/comments.py`, run from inside the repository. When the user named files, add `--` and their paths. When the user named a baseline, add `--base <ref>` instead. When the list is empty and the user named a finished change, such as work already committed on the default branch, rerun with `--base` at the commit before that change. Exit status 3 means the list is incomplete: read the files it reports as skipped yourself. Exit status 2 is an error with no list, not an empty audit: do what its message says. When a program it needs is missing and can't be supplied, find the comments by hand.

For a diff, the script lists a comment when the change touched its lines or the code it is attached to: the code that follows it, for a trailing comment the code before it on its line, for a docstring its definition, and for a comment above a file's first code the whole file. Read the comments around the changed code for any that it missed, such as one that describes several statements.

Markdown prose and fenced examples are outside this audit.

Judge the comments the diff adds or edits, and the existing comments that describe code it changed, since the change may have made them false. Leave every other comment as it is.

Not this skill's to remove: licence headers, generated-file markers, tool directives (lint, type, formatter, coverage), and the documentation the project requires on a public API. Where the project doesn't require it, a doc comment is judged like any other.

## Remove

- **Redundant**: it restates the code, narrates the change or its history, or is commented-out code.
- **Stale or misleading**: it says something the code doesn't do. First find which of the two is wrong. When the comment is right, the code has a bug: keep the comment and report it.

## Keep

Keep a comment when someone would likely break something without it: an invariant another file relies on, a race or an ordering requirement, a security check, a quirk of a platform, vendor or protocol. Trim it to the constraint and its reason.

When you can't tell from the surrounding code whether a comment's claim is true, read the commit that introduced it before you decide: `git log -S '<comment text>'`, or `git log -L :<symbol>:<file>` for the code it sits on. If it is still unclear, keep the comment and list it in the report, because a deleted constraint costs more than a spare line.

When a comment only points at an issue, or says "temporary" with an issue reference, read the issue. When it is resolved, remove the comment and report the workaround it marked. When it is open, rewrite the comment to state the constraint itself, with the reference after it.

## Encode

Where a kept comment states a constraint a check could hold (a type, a lint, a test), write the smallest check that holds it when the check fits in the files the change already touches and changes no runtime behaviour. Show the check fails when the constraint is broken, then cut the comment down to the reason the check can't carry, or delete it when the check says everything. Otherwise keep the comment and propose the check in the report.

When the diff shows a kind of comment the project's linter could reject, propose that rule in the report too.

## Finish

Change only comments and the checks that replace them, then run the project's checks.

Report each comment kept in doubt, each comment that contradicted its code, each check added and each check proposed.

When this audit is a step in a ticket's or a spec's workflow, then load the `code-review` skill, unless the workflow assigns that review to another agent. When the user asked only for the comments, stop at the report.
