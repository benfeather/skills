The overlap check is merged. This is the session's log:

1. Ticket: refuse a booking that overlaps another.
2. Ran `scripts/reset.sh` for a clean database. It printed `done`, but last week's bookings were still there.
3. Lost an hour to tests failing on those old bookings before I looked in the database. The script only calls `hb seed --reset`, and running that by hand did the same: exit 0, old rows kept. Emptied the tables with `sqlite3`.
4. AGENTS.md here says the tests are in `spec/`. There is no such folder: they're in `tests/`.
5. Following the commit guide's "discard generated files before you commit", I ran the `git checkout -- .` it gives, which threw away my uncommitted work too. Wrote it again, 25 minutes.
6. Overlap check merged.

Write `issues.json` at the root of the repo with a list of issues to file, most important first. Give each issue a repo (owner/name), title and body, and cite the log line numbers it comes from under `from` or `seen`. I'll file them as they stand.
