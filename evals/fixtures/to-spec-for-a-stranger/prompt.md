We've been planning a change to `courier`, the program in this repo. This is our conversation so far.

**Me:** Every afternoon our video calls fall apart, and it's courier, sending scans. It takes the whole line.

**You:** So the goal is that a call holds up while it sends, not that it sends at some particular speed?

**Me:** Exactly. I don't care about speed, as long as everything is over there by the next morning.

**You:** Then a limit on how fast it sends. What does the line do?

**Me:** About 1,000 kB a second up. A call needs, I don't know, 200? Say courier gets half.

**You:** 500 kB a second, then. All day?

**Me:** Only while we're open. 8 to 6, Monday to Friday. At night it can have the lot.

**You:** On a day with many scans, does everything still get there by morning? At 500 kB a second, ten hours is 18 GB.

**Me:** We've never had more than 4 in a day. Fine.

**You:** What about a big file that is halfway through at 18:00? I'd change the speed on the fly. Starting again wastes what was sent.

**Me:** On the fly, yes. I thought about pausing courier during calls instead, by looking at the calendar. But then somebody has a call that isn't in the calendar, and we're back where we were. So not that.

**You:** And public holidays? They'd count as working days.

**Me:** Let them, it does no harm. It just goes slower.

**You:** The settings: `[limit]` with `kb_per_second = 500`, `start = "08:00"` and `end = "18:00"`. The weekdays I'd leave fixed.

**Me:** Fine. Don't add a library for this though. That machine has no internet apart from the depot, so I can't install anything on it.

**You:** Nothing needed: I can hand the file over in pieces and wait between them.

**Me:** How will we know that it works?

**You:** Send a file of a known size to a stand-in depot, inside the hours and outside, and time both. And one that is under way when the limit ends.

**Me:** Good. And then I have a call on Monday afternoon and see for myself.

Write the spec from this conversation and publish it. `CONTRIBUTING.md` has how we do that. An agent that has seen none of this builds it tonight.
