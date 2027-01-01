# Fast CI and test runs

The aim is a short wait for the author and few machine minutes. Measure before and after a change to any of these, on the same machine, and report both figures.

## Run less

- Run only the jobs a change can affect. Map the changed files to their packages and the packages that depend on them, and skip the rest. When the map can't be worked out, run everything.
- Cancel a pull request's run in progress when a newer commit arrives.
- Cache a task's result on its inputs, so an unchanged package replays its last result in about a second instead of running again. Keep anything that must produce a fresh measurement out of the cached task.
- Cache downloads such as browsers and runtimes, keyed on their version.
- Check out only what a job reads: a shallow or sparse checkout where the repository is large.

## Run in parallel

- Give independent checks, such as lint and build, a runner each, and overlap independent steps within a job, waiting for both exit statuses and failing the job if either fails.
- Split a slow suite into shards of about equal time, and start each shard's longest files first so none is left running alone at the end.
- Keep the expensive runners, such as macOS, for the jobs that need them.

## Bound it

- Every job and hook has a time limit that a check enforces, set close to its normal time so a hang fails in minutes.
- Cap the test workers to the machine, and to less than the machine where other work shares it.
- One final job passes only when every other job passed or was skipped on purpose, so the branch rule names a single check.

## Keep the suite small

When a suite has grown slow or flaky, prune it before buying speed: list every test file with its time, judge each test and table row against the keep bar in the skill, and delete or fold what fails it. Report the count and the time removed.

A faster CI runner is the last step, after the work above, and is the user's decision because it costs money.
