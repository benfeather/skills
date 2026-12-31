---
name: wrap-up
description: "Pauses an orchestrator's run so a fresh agent can resume it from the record. Use when a session must end, a usage limit is near, or the user says to pause or stop a run."
compatibility: Requires T3 Code for its thread tools (`t3_thread_send`), and a run started with the `orchestrator` skill.
---

# Wrapping up a run

You are done when an agent with none of this thread could resume the run from its record. Launch nothing more and start no landing.

**Write the record first**, because a limit can cut you off before a worker answers. Add what only this thread holds: each report you haven't acted on, each decision and open question, and what waits on the user. For a review or a landing under way, record its PR, what is outstanding and how to check the last step took effect.

**Ask each working worker to checkpoint and stop.** Message its thread with `t3_thread_send` and `mode: "steer"`, and check the delivery it returns, recording the task id if the send started a new task: stop at the next safe point, commit partial work with `WIP: ` first in the message, checkpoint, skip the gate and report. Leave alone a worker that T3 Code has queued to resume after its own usage limit.

**Update the record as the replies arrive.** Mark `stopped` only a worker that confirmed its pause, with the next action for whoever resumes it. A `done` or `blocked` report keeps its meaning, recorded for the resume to act on.

Use `task_cancel` only when the user asked for work to be cancelled, not paused. It also stops that worker's delegates and PR watches, so record the status it returns, what the worktree may hold uncommitted and which watches stopped, and mark the row `stopped` only once the cancellation is confirmed.

Before you go, reconcile the record with the reports and landings still outstanding. Then tell the user what stopped and why, what didn't answer, what waits on them, and that "resume run `<slug>`" continues the run with the `orchestrator` skill.
