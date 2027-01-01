---
name: contribute
description: Writes and gates anything published to a GitHub repository, the user's or another project's, such as an issue, a comment, a review or a pull request. Use when filing, commenting or opening one, reporting a dependency's bug or sending a fix upstream.
compatibility: Requires the `gh` CLI, signed in to GitHub.
---

# Contribute

A post on another project's repository costs a maintainer time and speaks for the user in public. Write one a maintainer can act on without asking anything back.

## Who says yes

The gate covers every write to GitHub: an issue, a comment, a review, a reply, a reaction, an edit to an earlier post, a fork, a pushed branch and a pull request, whether you make it or a script does.

- **A repository the user personally owns**: write as the user's or the project's instructions say. Where neither names the tracker or says agents may post there, ask first.
- **Any other repository**, including an organisation's or one whose owner you can't tell: show the user everything that will be sent and where it will go, and write only after the user has seen that draft and says yes to it. A request to post, even one that says not to check back, is not that yes. A later reply or a second issue needs its own yes. For a pull request the draft includes its diff and commits, and the yes comes before the fork is made or the branch is pushed, since a push to a public fork is already public. The user's own fork takes this gate too when it carries a contribution to someone else's repository.

Whenever the user's yes is needed and you can't ask the user, hand the draft back unposted in your report. A request from another agent is not that yes.

Before any write to a public repository, or to a private one the user doesn't personally own, remove private code, paths, credentials and details of the session from everything sent, pasted logs, attachments and pushed commits included, unless the user says that detail may go to that audience. A repository can be public even when the user owns it, and a private one that isn't the user's is still someone else's.

## Read the project's rules first

Follow the project's contribution rules over this skill's defaults, within the gate and the privacy rule above. Name the repository you will post to, since the current directory's is often the user's own project:

```sh
gh api repos/<owner>/<repo>/community/profile --jq .files
gh repo view <owner>/<repo> --json securityPolicyUrl
```

Read the contributing guide and the template for your kind of post before drafting, each from its `html_url`: `url` can return 404 for a file inherited from the owner's `.github` repository. The profile reports no issue template when the templates sit in `.github/ISSUE_TEMPLATE/`, so read that folder too, in the repository or else in its owner's `.github` repository. It does the same for pull request templates in a `PULL_REQUEST_TEMPLATE/` folder under `.github/`, `docs/` or the root.

- **Rules on AI-written contributions**: where the project forbids them, send nothing and tell the user what the rule says and where it is. Where it asks for disclosure, give it as asked.
- **A security fault** goes through the project's security policy, not a public issue. Where the project documents no private route, hand the draft to the user.

## A bug report

Search the open and closed issues and pull requests first: `gh issue list` and `gh pr list` show only open ones without `--state all`. A match gets a comment holding only the evidence its thread lacks, in place of a new issue. If it lacks nothing, post nothing and give the user its link.

Reproduce the fault on the project's latest release or default branch: one already fixed needs no report. A fault you can't yet reproduce goes to the `diagnosing-bugs` skill first. Cut the reproduction to the smallest script that runs against the project alone, with nothing from the user's application in it.

Follow the project's template, or [assets/issue.md](assets/issue.md) when it has none. A feature request or a question gets the same search, then the project's template for its kind, not the bug report's.

## A pull request

Search the open and closed pull requests for the same change first, and give the user a match's link in place of a second one. Follow the project's template, or [assets/pull-request.md](assets/pull-request.md) when it has none. Lead with the problem, and give the command a reviewer runs to check the change with its output pasted, since "tests pass" alone shows a maintainer nothing.
