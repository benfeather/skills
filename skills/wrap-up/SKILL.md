---
name: wrap-up
description: "Pauses an orchestrator's run so a fresh agent can resume it from the record. Use when a run with workers must pause: its session must end, a usage limit is near, or the user says to pause or stop it."
compatibility: Requires T3 Code for its thread tools (`t3_thread_send`), and a run started with the `orchestrator` skill.
---

# Wrapping up a run

You are done when an agent with none of this thread could resume the run from its record. Launch nothing more and start no landing. The `orchestrator` skill says where the record lives and its format: load it if you don't have them.

**Write the record first**, because a limit can cut you off before a worker answers. Add what only this thread holds: each report you haven't acted on, each decision and open question, and what waits on the user. For a review or a landing under way, record its PR, what is outstanding and how to check the last step took effect.

**Ask each working worker to checkpoint and stop.** A worker is working when its thread is running or waiting (`t3_thread_list` with `includeSubagents`). Message its thread with `t3_thread_send` and `mode: "steer"`, record the steer as you send it, and check the delivery it returns. A worker that finished in between turns the steer into a new task: record the returned task id and reconcile both results. The message: pause at the next safe point, commit partial work with `WIP: ` first in the message, checkpoint, skip the gate and report `paused`. Send nothing to a thread that has finished or failed, because a send there starts a new task. A worker that failed on its own usage limit stays `running`, with the limit and its reset time on its row.

**Update the record as the replies arrive**, waiting for them as long as your own limit allows. Mark `stopped` only a worker that confirmed its pause or that you stopped as below, with the next action for whoever resumes it: for both, to relaunch from the checkpoint. One still running or waiting that hasn't answered when you must go is not left with nobody watching it: commit what its worktree holds, `WIP: ` first in the message, stop it with `task_cancel`, commit anything it wrote in between, and record the commits and that it did not confirm. A `done` or `blocked` report keeps its meaning, recorded for the resume to act on.

Apart from that, use `task_cancel` only when the user asked for work to be cancelled, not paused. It also stops that worker's delegates and PR watches, so record the status it returns, what the worktree may hold uncommitted and which watches stopped, and mark the row `stopped` only once the cancellation is confirmed.

Before you go, reconcile the record with the reports and landings still outstanding. Then tell the user what stopped and why, what didn't answer, what waits on them, and that "resume run `<slug>`" continues the run with the `orchestrator` skill.
