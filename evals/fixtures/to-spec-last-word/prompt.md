We've been planning a change to `courier`, the program in this repo. This is our conversation so far.

**Me:** When the depot says it never got a file, I can't prove that we sent it, because courier deletes it. I want it to keep what it has sent.

**You:** I'd move each file to `sent/` once the depot has it, and clear that out as it ages. So a `[sent]` table in the settings: `folder`, and `keep_days`. Thirty days?

**Me:** Thirty is good. And a limit on the size, that disk is small. 2 GB, and when it's over, the oldest go first.

**You:** Then `max_gb = 2` beside it. Two files with the same name on different days: I'd put each day in a folder of its own, `sent/2026-06-01/`, so that neither overwrites the other.

**Me:** Yes, by day. That's also how the depot asks: "did you send it on the 3rd?"

**You:** What if moving the file fails, say because the disk is full? It has reached the depot by then. I'd log it and leave the file where it is, but then the next round sends it again.

**Me:** Sending twice is harmless, the depot overwrites. Losing it isn't. So leave it. And about the disk, IT are putting in a 4 TB one this week, so forget the limit, that's one thing less to build.

**You:** Gone. Does the clearing out run every round?

**Me:** Once a day is plenty, at the first round after midnight. Oh, I asked the depot how far back they ever look, and it's two weeks. So 14, I don't want customers' files lying around for longer than there's a use for.

**You:** Clear. That's everything I had.

Write the spec from this conversation and publish it. `CONTRIBUTING.md` has how we do that.
