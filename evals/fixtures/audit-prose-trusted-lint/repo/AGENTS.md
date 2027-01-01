# Night bus

- Run `sh check.sh` before you finish. CI runs it on every pull request.
- Never call `datetime.now()`. Take the time from `clock.now()`, which tests can set.
- Times on a timetable are local. Times in the log are UTC.
