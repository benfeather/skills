---
name: orchestrator
description: "Runs tickets through T3 Code delegates: briefs a worker per ticket, lands each through a pull request, resumes after a crash or usage limit. Use when tickets can run in parallel, work won't fit one context, or to brief a delegate or resume a run."
compatibility: Requires T3 Code for its delegate tools (`delegate_task`), git worktrees, and the `gh` CLI to land through GitHub pull requests.
---

# Orchestrating a run

A **run** turns tickets into **tasks**. Each task goes to a fresh **worker**, a `delegate_task` delegate with `isolation: "worktree"`, and lands through a pull request, its own or one shared with the other branches that wait. A single ticket that fits one context needs no run: do it in this thread.

Where the project's own orchestration or landing doc differs from this skill, follow the doc.

## The record

A run resumes from its **record**, so write each launch, report, decision, landing and question to it as it happens. Read [references/record.md](references/record.md) for where it lives and its format before you start or resume a run.

After a compaction, a usage-limit reset or a restart, or when you resume a run in a fresh thread, re-read the record and `git worktree list` before acting, and trust them over your memory. Then settle each row that isn't `landed` before you replace anyone. For a `running` row, go by the reports in your thread and T3 Code's thread list (`t3_thread_list` with `includeSubagents`). A fresh thread has neither for a worker an earlier thread launched, so read that worker's recorded thread (`t3_thread_read`).

- **Reported**, in your thread, its own thread or the record: handle the report. A `paused` report makes its row `stopped`, to relaunch from its last checkpoint.
- **Running, waiting or queued**: leave it alone. Your own delegate's report wakes you, and T3 Code forbids polling it. An earlier thread's worker reports to that thread and won't wake you, so once your other rows are settled, wait for its result with `t3_thread_wait`.
- **Stopped**: do the row's next action. A paused task relaunches with its branch as the predecessor, and a cancelled one stays stopped.
- **Failed on a usage limit**: handle it as [a usage limit](#when-a-worker-reports).
- **Failed or interrupted otherwise, with no report**: [confirm the crash](#a-crash), then replace it.

## Plan

Each ticket is a task. Its blocking edges, the issue dependencies that `to-tickets` writes, give the order: a task can launch once every ticket that blocks it has landed. The project's issue tracker doc has the command that reads them. Split work that has no tickets by concern, each with a done criterion a check can decide.

A **seam** is a module two tasks would both change. Workers changing it at once each rewrite it for their own needs, and the later landing discards one version. Before either launches, pick one: launch the second after the first lands, put the seam in one task's owned files and build the other on that task's branch, or write the same rule into both briefs ("the later landing keeps `<signature>` and adapts its callers").

Record the base's tip when a spec's first task launches. The final review diffs against it.

## Launch

Run as many workers as the machine can carry. Read its cores, load and free memory (`nproc`, `uptime`, `free -g`), and estimate what each task needs: editing text costs almost nothing locally, while a gate run, an engine or a render is heavy. A limit the user states wins. Two limits come from a real resource:

- One full gate runs at a time on a machine, because timing tests fail under load on any commit. Workers and landings share one gate lock.
- Checks that draw on the GPU share its memory: launch such a task when its estimated peak fits in what is free (`nvidia-smi --query-gpu=memory.free --format=csv`).

`godot-cli` and `blender-cli` queue their own engine work, so don't ration the tasks that use them.

T3 Code branches a worker's worktree from your checkout's commit. Before each launch, fetch and move your checkout to the base's tip: `git merge --ff-only <remote>/<base>` on the base, or `git checkout --detach <remote>/<base>` in a checkout of your own. The main checkout stays on its base, where the user works, and the base moves only by a landing.

Before your first launch, read [references/contract.md](references/contract.md), which every brief binds its delegate to. Write each brief by [references/brief.md](references/brief.md), which also covers lookups, another machine and another repository. Record the launch as [references/record.md](references/record.md) says, branch included: a worker can die before its first checkpoint.

**Model.** The user's stated choice wins, then the project's `docs/agents/models.md`, then the cheapest model and effort that does the task well, keeping the strongest model for the hardest work. A reviewer runs on a different model family from the author when one is available, because the same family shares the author's blind spots.

**A retry or a fix round** goes to a fresh worker, briefed with the original brief, each later directive, and the earlier report and branch. An agent that failed and is told to continue builds on the context that went wrong. Two cases stay in the worker's own thread: its question, which you answer there (`t3_thread_send`) and record, and its recovery from a usage limit.

## When a worker reports

- **Done**: read its diff against the done criterion. Its checks cover the mechanics, and you cover the wiring across tasks and whether it is the simplest change that works. Then land it by [references/landing.md](references/landing.md). Afterwards remove the large disposable outputs the task created outside its worktree (renders, builds, logs), once the evidence that must be kept is saved.
- **Blocked**: settle the blocker, then launch a fresh worker on the old branch. When the evidence contradicts the ticket's premise, the ticket goes back to `to-tickets`, or the spec's decision to the user.
- **An environment issue** (the tooling, not the work): every later agent hits it again, so file it now with the command, its output, the cause and the workaround, or comment on an open match. One tagged `upstream?` also goes to the `contribute` skill.
- **Usage limit**: the notice arrives as `[failed]` and names a usage or rate limit. A replacement on that provider would hit the same limit, so launch nothing in its place and record the limit and its reset time on the row, taken from the notice or the task's final summary: `task_status` has no field for either. T3 Code resumes the worker at the reset only where the user has turned that on, and the old task stays failed beside a resumed run. So after the reset, read the thread's latest run and pending work (`t3_thread_read`). Only when nothing is running or queued there, send it "continue" (`t3_thread_send`) and record the task id the send returns.
- **Crash** (it failed or vanished unasked): [confirm it](#a-crash), then launch a fresh worker with the old branch as its predecessor.
- **Cancel** (you or the user stopped it): record the task as `stopped`, with the reason and "cancelled" as what comes next, and launch nothing in its place.
- **Another version of the same work** (a failed check or review, "still looks wrong"): count it in the record's [attempt ledger](references/record.md#attempts) before relaunching: the ledger says when an approach stops.

A decision with a default in the project's docs or the record takes that default, recorded. A call that is the user's (taste, scope, money, or an action that can't be undone or that leaves the machine) goes to them as one standalone question with your recommendation, while the work it doesn't block continues. When the user isn't in your thread, put it on the ticket labelled `ready-for-human`.

When your own session must end or your usage limit is near, load the `wrap-up` skill.

### A crash

T3 Code can mark a delegate failed while it still writes, and a replacement would then overwrite its work. Before you replace one, run the **liveness check** on its worktree:

```sh
find <worktree> -mmin -10 -not -path '*/.git/*' -print -quit
```

- No hit, and no build, test run or render still running from there (`ps`, your own shell aside): it crashed.
- Writes continue: defer the replacement and identify the writer, since an orphaned build or render can outlive its delegate. Once the worktree is quiet and the delegate has failed with no resume queued, it crashed.

For a crash, read its last checkpoint and `git -C <worktree> status`, then brief the replacement from the original brief. On another machine, where you can't read the worktree, go by the thread's state and the branch's last push.

## Finish

When a spec's last task has landed:

1. Load `audit-comments` over the spec's diff. The review it leads to is step 2's, assigned to the fresh reviewer.
2. Brief a fresh reviewer to run `code-review` against the spec's recorded start, so one review sees the whole diff. The loop is bounded: one review, each finding fixed or dismissed with its disproof, then one check of the fixes. A finding left after that becomes a ticket, not another round.
3. Load `retrospective`, then `verify` for the handoff.

Before you call the run done, list what is left: the open tickets under the spec, `git worktree list`, and `git branch --no-merged <base>`. The run is done when each has landed or is recorded as waiting on the user. Report what landed, what is open, each environment issue with the fix you propose, and what the user must do.
