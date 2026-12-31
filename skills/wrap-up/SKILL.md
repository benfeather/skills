---
name: wrap-up
description: "Pauses an orchestrator's run so a fresh agent can resume it from the record. Use when a session must end, a usage limit is near, or the user says to pause or stop a run."
compatibility: Requires T3 Code for its thread tools (`t3_thread_send`), and a run started with the `orchestrator` skill.
---

# Wrapping up a run

You are done when an agent with none of this thread could resume the run from its record. Launch nothing more and start no landing.

**Write the record first**, because a limit can cut you off before a worker answers. Add what only this thread holds: each report you haven't acted on, a landing under way and the step it reached, each decision and open question, and what waits on the user.

**Leave a worker `running`** when only your own session or usage limit is ending: the agent that resumes settles its row.

**Ask a worker to stop** only when the user asked for that, or the machine it runs on is going away. Message its thread (`t3_thread_send`): finish the step you are on, commit it with `WIP: ` first in the message when it is half-done, checkpoint, skip the gate and report. Mark its task `stopped` when the report arrives.

Cancelling loses what a worker hasn't committed. Cancel one that hasn't answered only when the user asked for it to stop, and say in its row that its worktree may hold uncommitted work.

Before you go, check each row's status against T3 Code's thread list. Then tell the user which workers still run, what stopped and why, what waits on them, and that "resume run `<slug>`" continues the run with the `orchestrator` skill.
