# Vet a performance number

Answer each question from a run, not from reading the code, before you report a performance number or act on one. For a ballpark the user asked for, one run is enough: answer questions 4 and 7 and say it was one run. A choice between options is not a ballpark.

First write the claim in the words you would ship, such as "export is 30% faster at p50 on the 60k-row dataset", and read what the measurement script times, counts and ignores. Check the machine's load with `uptime`: other agents may share it, so interleave the sides when you cannot quiet it.

1. **Why not twice as fast?** Name the limiter from a profile, taken in a run you don't report because profilers slow the work. When the load generator saturates first, you measured the load generator.
2. **Was each side tuned?** Run each side as production runs it: release build, production flags, the same batching, pools, caches, versions and data. A side on defaults compares configurations, not code.
3. **Did it break a limit?** Check the result against disk and network bandwidth, cores times cost per operation, and the share of the run the changed piece took: removing 10% of a run makes it at most about 11% faster. A result past a limit measured a cache, a no-op or a bug.
4. **Did anything fail?** Count failures and check that outputs are correct, not only present. Rejections are fast and retries are slow.
5. **Does it reproduce?** Run each side at least five times, alternating. From the project's checkout, run `ab.py` in this skill's `scripts/` folder by its full path (`--help` gives its options). It runs both commands in the directory you call it from, so the project's relative commands work, interleaves them and reports each side's median and range. A gap inside the run-to-run spread is no measurable difference.
6. **Does it matter?** Beside a micro result, measure the end-to-end path a user waits on, at realistic sizes, and give the micro result as a share of it.
7. **Did the work happen?** Confirm the work ran inside the timed region: rows written, the result used. An iterator nobody reads, a promise nobody awaits and a timeout all give numbers for work that never ran.

Report the verdict first (faster, slower, no measurable difference or inconclusive), then the number with its unit, run count, range and limiter. It is inconclusive when you cannot name the limiter, a side ran untuned, or question 4 or 7 has no answer.

## Moving a number over repeated attempts

- Agree with the user one metric, its direction and a stop rule that pairs a target with a floor on attempts, so that a lucky early run cannot end the work.
- Build the measurement as one command that prints the metric, its error count and a count of the work done. Check that it shows the user's complaint, vet it with the questions above, commit it, and leave it unchanged for the rest of the run.
- Make one change per attempt, each from a named mechanism such as "move X off the boot path, because it blocks the first frame". Keep a change only when the metric moves past the noise and the tests still pass. Otherwise revert it whole, including a change that might help.
- Log every attempt, kept or reverted, with its hypothesis and its before and after, and read the log before the next one.
- Report baseline to final, each kept change in a line, the measurement command and the best idea left untried.
