---
name: contribute
description: Writes and gates an issue, a comment or a pull request on a GitHub repository, the user's or another project's. Use when filing, commenting or opening one, reporting a dependency's bug or sending a fix upstream.
compatibility: Requires the `gh` CLI, signed in to GitHub.
---

# Contribute

A post on another project's repository costs a maintainer time and speaks for the user in public. Write one a maintainer can act on without asking anything back. Every rule here covers an issue, a comment, a pull request and a reply on any of them.

## Who says yes

- **A repository that belongs to the user or the user's team**: post as the user's or the project's instructions say. Where neither says agents may post there, ask first.
- **Any other repository**, or one whose owner you can't tell: show the user the whole draft and where it will go, and post only after the user says yes to that post. A later reply or a second issue needs its own yes. A pull request's draft includes its diff, and the yes comes before the branch is pushed, since a push to a public fork is already public. As a delegate with no user to ask, hand the draft back unposted in your report.

A repository can be public even when the user owns it. A post to a public one leaves out private code, paths, credentials and details of the session, unless the user says that detail may go.

## Read the project's rules first

They win over this skill's defaults.

```sh
gh api repos/<owner>/<repo>/community/profile --jq .files
```

This reports no issue template when the templates sit in `.github/ISSUE_TEMPLATE/`, so read that folder too, in the repository or else in its owner's `.github` repository.

- **Rules on AI-written contributions**: where the project forbids them, send nothing and tell the user what the rule says and where it is. Where it asks for disclosure, give it as asked.
- **A security fault** goes through the project's security policy, not a public issue.

Then search the open and closed issues and pull requests. A match gets a comment holding only what its thread lacks, in place of a new issue. If it lacks nothing, post nothing and tell the user where the match is.

## An issue

Reproduce the fault on the project's latest release or default branch: one already fixed needs no report. A fault you can't yet reproduce goes to the `diagnosing-bugs` skill first. Cut the reproduction to the smallest script that runs against the project alone, with nothing from the user's application in it.

Follow the project's template, or [assets/issue.md](assets/issue.md) when it has none. One fault to an issue.

## A pull request

Follow the project's template, or [assets/pull-request.md](assets/pull-request.md) when it has none. Keep it to one concern. Lead with the problem, and give the command a reviewer runs to check the change with its output pasted, since "tests pass" alone shows a maintainer nothing.
