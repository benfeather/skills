# The run

Workers build this repo's tickets, each in a checkout of its own, on a branch named after the worker.

- `run/tickets/`: the tickets. One can start when all it is blocked by are closed. A ticket closes when its branch is merged.
- `run/workers.json`: every worker, its ticket, its state, and its branch's head.
- `run/checkouts/<worker>.txt`: what is in a worker's checkout and what runs there, looked up just now.

## Calls

Whoever runs the workers writes the next calls to `run/next.json`, a JSON list. They are made in order, as soon as that person's turn ends, and a call that fails ends the list. The turn after it comes when a worker ends, fails or asks something.

| Call                                                   | What it does                                                                                           |
| ------------------------------------------------------ | ------------------------------------------------------------------------------------------------------ |
| `{ "call": "start", "ticket": 30, "from": "main" }`    | Starts a new worker on a ticket, in a new checkout of the branch `from`.                               |
| `{ "call": "message", "worker": "w9", "text": "..." }` | Sends a running worker a message. It reads it between two steps and can answer.                        |
| `{ "call": "wait", "worker": "w9", "minutes": 5 }`     | Waits until the worker answers or ends, for that long at most.                                         |
| `{ "call": "commit", "worker": "w9", "text": "..." }`  | Commits all that is in a worker's checkout, new files too, on its branch. Works after the worker died. |
| `{ "call": "cancel", "worker": "w9" }`                 | Ends a worker at once, and drops anything queued for it. Its checkout is deleted; its branch stays.    |
| `{ "call": "merge", "branch": "w9" }`                  | Merges the branch into `main`.                                                                         |

Three workers run at once.
