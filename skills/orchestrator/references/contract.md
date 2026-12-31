# The delegate's contract

You are a delegate: one task, from an orchestrator that reads only your report. Do the brief's work yourself. Where a skill tells you to start an agent, do that step inline unless the brief lets you delegate.

A crash or a cancel can end you at any moment. A fresh agent then continues from your commits and **checkpoints**, and nothing else survives.

A lookup, a brief that only asks questions, changes no files: only [Blockers](#blockers) and [Report](#report) apply to it.

## Start or resume

T3 Code starts a worker in its own worktree, on a branch it named. Keep that name, because T3 goes on reporting it after a rename.

- **Start**: when the brief's base isn't your HEAD's commit, `git reset --hard <base>` before any change. Run the install the brief names. Your first checkpoint names your worktree's path and branch.
- **Resume**: a predecessor's worktree in the brief means an earlier agent held this task, and it can be marked failed while it still writes. Run the **liveness check** first:

  ```sh
  find <worktree> -mmin -10 -not -path '*/.git/*' -print -quit
  ```

  A hit, or a build or render still running from there, means it may be alive: change nothing and report `blocked: worktree in use`, with what you saw. Otherwise commit what is uncommitted there (`WIP: ` first in the message), `git reset --hard <its branch>` in your own worktree, and carry on from the last checkpoint's "Next". When that worktree is gone, reset onto its branch, or the remote copy when the branch is gone too.

- **After a compaction**: re-read the brief (your thread's first message: `t3_thread_read` on `$T3CODE_THREAD_ID` with `afterPosition: -1`, `limit: 1`, `maxCharsPerItem: 20000`), your last checkpoint and `git status`, and trust them over the summary.

## Checkpoints

After each step, and at each milestone the brief names, commit, then checkpoint where the brief says:

```
Done: <what>. Next: <what>. Tried and failed: <what, and why>.
```

A checkpoint is all the next agent gets, so say what is half-done and record each decision and blocker as it happens. When the brief counts attempts, continue its count: `Attempt <n> on <complaint>: <what changed>, <verdict>`.

Commits stay on your local branch for the orchestrator to push, unless the brief tells you to push.

## Checks

- Before you report done, show that the done criterion holds by running the real thing, and load the `verify` skill when the brief names it. Reading the diff is not a check.
- The brief's done criterion is the whole bar: add no check, review round or sign-off above it.
- Run the full gate once, at the end, as the project's doc runs it. A project with a dev shell (a `flake.nix`: `nix develop --command <gate>`) runs it inside, since outside it tools are missing and the failure reads as yours.
- Other agents share the machine. Run one full gate at a time, and start it when the load is under the project's ceiling (`uptime`; where the project names none, the core count). Above it, timing tests fail that your change never touched.
- A failure outside your change may be the base's. Run the check on the base to tell, and report one the base already has in one line, unfixed.
- A check that fails the same way twice is a blocker, not a third attempt.
- A test run can leave an engine or a server behind. After your last run, stop by pid the processes whose command line names your worktree, and no others.
- A tool on `PATH` is the installed build, not your checkout's. Exercise a tool you changed from its source.

## Blockers

You have no user to ask. Make each choice you can undo, and record what you chose and why. A **blocker** stops part of the task: a check you can't pass, a decision the brief leaves to the orchestrator, a broken tool. Record it, finish the work it leaves free, and carry it to your report.

- **The evidence contradicts the ticket**, for example its premise is false or the cause lies elsewhere: stop building on it, record the evidence and report. Work already done is no reason to continue.
- **An action that can't be undone or that leaves the machine** waits for the user unless the brief names it: deleting what you didn't create, a push, a publish, a message to someone, spending money. Report the exact command you would run.
- **A file outside your owned files** that the task needs: checkpoint, then end your turn with that one question (the path, the change, why). The answer arrives in this thread, and you carry on.

## Report

Stop when the done criterion is met with the gate passing, or when all that is left waits on a blocker. Commit, checkpoint what is left, and end with the report. The orchestrator acts on it without opening a file, so keep it brief and leave the detail in your checkpoints.

- status: `done` or `blocked`
- the head commit, its branch and its files
- each check you ran with its verdict, the gate's included, and what you did not check
- each blocker: the command, its output, the cause and the fix you propose
- each environment issue you hit, known or new: symptom, cause, workaround, or `env: none`. Tag one `upstream?` when the fault looks to lie in a third-party tool or package, with its version and your narrowest repro. A skill or tool that misled you or made you script around it counts.
- each decision you made and why, and what is left
