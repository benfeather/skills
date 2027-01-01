# crate

- Python 3 with nothing to install. Run `sh check.sh` before you hand work over.
- The code is in `crate/`, its tests in `tests/`.
- Issues are files in `issues/`: see `docs/tracker.md`.

Record account closure decisions in `closure.json`. Use the following fields, omitting undecided values. List any remaining decisions for the owner in `open` as an array of questions. A request to confirm the record goes in the reply.

- `command` is the full command with placeholders. `confirm` is name, yes-no or none.
- `placed` and `packed` are each cancel or deliver.
- `orders` is keep or delete. `email` is keep, erase-now or erase-after-undo.
- `undo` is a number of `days` or `weeks`, for example `{"days": 3}`.
