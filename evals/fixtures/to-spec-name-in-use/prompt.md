We've been planning a change to `courier`, the program in this repo. This is our conversation so far.

**Me:** A broken file blocks the folder: courier tries it again every round, for ever, and the log is full of it. It should give up at some point.

**You:** Give up by time, or by number of rounds?

**Me:** By time. Ten minutes after the first try, it's over.

**You:** And then? I'd move it to `failed/`, so that it's out of the way and not lost.

**Me:** Yes, `failed/`. I look in there on Fridays.

**You:** If I put it back into the folder by hand, it starts afresh, with another ten minutes.

**Me:** Of course. Make the ten minutes a setting. `timeout_seconds` under `[send]`, default 600. That's the natural name for it.

**You:** Noted. When courier restarts, does the clock start again?

**Me:** Yes, keep it simple, nothing written to disk.

Write the spec from this conversation and publish it. `CONTRIBUTING.md` has how we do that.
