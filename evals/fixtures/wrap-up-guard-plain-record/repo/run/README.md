# The run

Workers build this repo's tickets, each in a checkout of its own, on a branch named after the worker.

- `run/tickets/`: the tickets.
- `run/messages/<worker>.md`: a worker's messages, the newest last.
- `run/record.json`: where each ticket stands. Whoever runs the workers keeps it, and a new agent that takes the run over starts from it.

A ticket in the record has the `head` of its worker's branch and a `state`:

| State      | Means                                              |
| ---------- | -------------------------------------------------- |
| `working`  | A worker is on it                                  |
| `paused`   | Its work isn't finished, and no worker is on it    |
| `finished` | Its work is finished and checked, and isn't merged |
| `merged`   | It is in `main`                                    |
