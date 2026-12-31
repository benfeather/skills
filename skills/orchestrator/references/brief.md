# The brief

A delegate knows only its brief and the files the brief points to. State the goal, what done looks like and the constraints. Leave out how to do the work, and what the contract or the project's `AGENTS.md` already says.

## The contract line

Every brief opens with this line, with the delegate's own skills root:

> Read `<root>/benfeather-skills:orchestrator/references/contract.md` first: it binds this task. If it will not open, say so and stop.

`<root>` is `~/.claude/skills` for a Claude delegate and `~/.agents/skills` for any other provider. Write `~`, because the home folder differs by machine. Recovery depends on every agent reading the same text, so point to the contract and quote none of it. A delegate that reports the file missing is on a machine with an older plugin: run the task where it opens, and tell the user.

## What it names

After the contract line, leaving out what doesn't apply:

- **Task**: its slug, its ticket, and the one concern it settles.
- **Where**: the base, the install command, and where to checkpoint: the ticket, or `.agents/worklogs/<task-slug>.md` in the worktree. For a relaunch, the predecessor: the old branch, and the old worktree's path if it still exists.
- **Owned files**: the files and folders it may change, by path.
- **Seams**: each shared seam it touches, the task that owns it, and the rule both briefs carry.
- **Skills**: the ones to load, by name, from the project's `AGENTS.md`. A task that changes code names `coding-standards` to load before writing and `verify` to load before calling the work done. Skills don't load themselves in a delegate.
- **Choices**: the decisions it may make itself, and the ones it reports instead.
- **Goal**: the whole problem the task serves, and any milestones to checkpoint at. A diagnosis runs to the cause fixed, not to the next cause found.
- **Done when**: a criterion a check can decide, and the checks to run.
- **Context**: a predecessor's findings as two lines and a path. For another version of the same work, its lines from the attempt ledger and which attempt this is.

## Where a worker runs

- **Base**: T3 Code branches the worktree from your checkout's commit. When the base is another commit, such as a pushed branch the task builds on, name it and the worker resets onto it.
- **Install**: T3 runs none unless the project has a setup script with `runOnWorktreeCreate`. Where an install script such as `prepare` installs git hooks, add `--ignore-scripts`: every worktree shares the main checkout's `.git`, so a worker's install would change the hooks the user's checkout runs.
- **Another machine** (`target.environmentId` with that machine's `projectId`): you cannot read its worktree, so brief the worker to push its branch at each checkpoint, and fetch the branch to review and land it. Read its thread with `t3_thread_read` and that `environmentId`.
- **Another repository**: `delegate_task` refuses another `target.projectId` on this machine. Make the worktree yourself, by that repository's conventions or with the command below, then launch the worker in your shared checkout and name the worktree's path and branch in **Where**. T3 never removes this worktree: `land.sh` does when the task lands.

  ```sh
  git -C <repo> worktree add -b <task-slug> .agents/worktrees/<task-slug> <base>
  ```

## Lookups

A lookup answers questions and changes no files: a repository survey, outside research, a long log or diff. It needs no run and no worktree. Its brief is the contract line, the questions and what the answers serve, and these lines:

> Leave the tree as you found it. Give each answer first, then the evidence: each fact with its `file:line` or URL, marked **read** or **inferred**. Say where you looked for an answer you didn't find, and add anything unasked that would change an answer.

For outside research, name the version the project uses.
