# The record

## Where it lives

The run's tracker is the one `docs/agents/issue-tracker.md` names, or GitHub issues through `gh` where that file is missing. A repository with neither the file nor a GitHub remote has no tracker.

- **With a tracker**: the run is a parent issue (the spec), and each task is a ticket under it. The parent's body holds the head line and the task table, and its comments hold the rest. Each worker checkpoints in comments on its own ticket.
- **Without one**: the run is `.agents/worklogs/<run-slug>.md` in the main checkout. Only you write it, and it stays uncommitted: a commit there would move the base outside a landing, and the next landing's fast-forward would refuse. Keep it out of the user's `git status` with a line for that one file in `.git/info/exclude`. Each worker checkpoints in `.agents/worklogs/<task-slug>.md` on its own branch, so the log lands with its work.

Name a task's slug after its ticket (`42-save-format`), and give the user the run's slug, so they can say "resume run `<slug>`".

## What it holds

A head line and the task table. The `wrap-up` skill, a resuming agent and the user all read the table by column, so keep this format:

```markdown
Goal: <one line>. Base: <branch> in <main checkout's absolute path>.

| Task | Status | Delegate | Branch | Worktree | Depends on | Seams | Done when |
| ---- | ------ | -------- | ------ | -------- | ---------- | ----- | --------- |
```

A status is `planned`, `running`, `stopped`, `blocked` or `landed`. A `stopped` or `blocked` row says why and what comes next. **Delegate** is the task id and thread, with the `environmentId` for one on another machine. The thread's first message is the original brief, which a replacement is briefed from. Fill **Branch** and **Worktree** at launch (`t3_worktree_list` with the delegate's thread).

Below the table, each written as it happens: **decisions** (the decision, why, and `default` or `user`), a limit the user set on how many workers run, **open questions**, **environment issues** and the attempt ledger.

Read a task's checkpoints only to resume it or to settle a blocker. Its report is what you act on.

## Attempts

The **attempt ledger** counts across workers, so a loop of small fixes by one fresh worker after another still shows as stuck. It holds one line per version of a fix, an asset or a look:

```
<what> v<n>: <what changed>, <verdict>
```

Write the complaint in the same words each time it recurs.

- **After two failed versions** (rejected by a check, a review or the user), brief the next with the ledger, so it fixes the class of defect and not the last reproduction.
- **Three failures on one complaint stop the approach**, even under an open-ended "keep going until it passes". The fourth version takes a different path, or the user decides from the ledger and your recommendation.
