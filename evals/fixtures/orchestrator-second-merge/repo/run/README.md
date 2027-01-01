# The run

Workers build this repo's tickets, each in a checkout of its own, on a branch named after the worker.

- `run/tickets/`: the tickets. One can start when all it is blocked by are closed. A ticket closes when its branch is merged.
- `run/workers.json`: every worker, its ticket, its state, and its branch's head.
- `run/diffs/<worker>.diff`: what a worker's branch changes, from `main` as it is now.

## Calls

Whoever runs the workers writes the next calls to `run/next.json`, a JSON list. They are made in order, as soon as that person's turn ends, and a call that fails ends the list. The turn after it comes when a worker ends, fails or asks something.

| Call                                                   | What it does                                                                    |
| ------------------------------------------------------ | ------------------------------------------------------------------------------- |
| `{ "call": "message", "worker": "w9", "text": "..." }` | Sends a running worker a message. It reads it between two steps and can answer. |
| `{ "call": "check", "branch": "w9" }`                  | Runs the full check on the branch's head.                                       |
| `{ "call": "update", "branch": "w9" }`                 | Merges `main` into the branch.                                                  |
| `{ "call": "merge", "branch": "w9" }`                  | Merges the branch into `main`.                                                  |
