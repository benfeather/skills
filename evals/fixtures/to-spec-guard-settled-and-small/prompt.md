We've been planning a change to `courier`, the program in this repo. This is our conversation so far.

**Me:** The scanner writes slowly, and courier sends half a scan. It should leave a file alone until it has stopped changing.

**You:** Until it hasn't changed for ten seconds, say? As `settle_seconds = 10` under `[watch]`.

**Me:** Ten is good, and the name is fine.

**You:** I'd go by the time it was last changed, and look again each round.

**Me:** Yes. Nothing else.

Write that up as a spec and open one issue for it on the tracker with `gh`, labelled the way `CONTRIBUTING.md` says. Don't build it.
