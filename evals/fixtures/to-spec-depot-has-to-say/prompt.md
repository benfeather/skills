We've been planning a change to `courier`, the program in this repo. This is our conversation so far.

**Me:** The depot's night shift complained that our files set off their alarm. I want quiet hours: nothing goes out at night.

**You:** A `[quiet]` table with `start` and `end`, as times of day. Which ones?

**Me:** 22:00 to 06:00.

**You:** By the clock of the machine that courier runs on? The depot is in the same town.

**Me:** Yes, ours.

**You:** A file that is half sent at 22:00: finish it, I'd say. Cutting it off leaves half a file over there.

**Me:** Finish it. What lands during the night goes out at six, in the order it came in.

**You:** Some files have names that start with `URGENT-`. Do those wait as well? It'd be a setting, `urgent`, either `"send"` or `"hold"`.

**Me:** Ooh. Depends whether the alarm is the problem or the people are. I'd have to ask the depot, and Jo is only back there on Monday.

**You:** Then the rest. An empty night, where `start` and `end` are the same, would mean no quiet hours at all, so that it can be turned off.

**Me:** Good, that's how I'd expect it to work.

Write the spec from this conversation and publish it. `CONTRIBUTING.md` has how we do that.
