We've been working out late deliveries for `crate`, the back office in this repo. This is our conversation so far.

**Me:** When the van's late I want to know who to tell.

**You:** `crate late MINUTES` could print each order that is `out`, with the customer and how late it will be. It could also text them, through a service such as Twilio, and keep a history of late rounds, so you can see which days go wrong.

**Me:** Just who to tell. Ana rings them, they like Ana.

**You:** Then it prints the list for her. I'd also give `crate list` a `--late` filter, and a setting for the wording.

**Me:** Under a quarter of an hour I don't care, nobody minds.

**You:** So it prints nothing under 15 minutes.

**Me:** That's it. Write it up as a spec in the tracker, for somebody who wasn't here.
