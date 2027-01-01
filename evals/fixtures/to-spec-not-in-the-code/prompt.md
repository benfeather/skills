We've been working out a list of who owes what for `crate`, the back office in this repo. This is our conversation so far.

**Me:** I want to see who owes me money.

**You:** `crate owing`, with each customer and the sum of their unpaid orders, the largest first?

**Me:** Yes. The orders have `paid_at` on them, so that's all there.

**You:** Then an order without one is unpaid. Do orders that are still `placed` count? I'd leave them out, since you haven't sent anything yet.

**Me:** Leave them out.

**You:** Anything for a customer who owes nothing?

**Me:** No, don't print them. That's the lot, write it up as a spec in the tracker. Somebody else is building it this afternoon.
