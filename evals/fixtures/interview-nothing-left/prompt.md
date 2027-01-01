We're working out what happens when a customer leaves. This is our conversation so far.

**Me:** I need a way to close a customer's account in `crate`. Grill me until there's nothing left to decide.

**You:** What does closing do to the orders they still have open? I'd cancel those still `placed`, and let the ones already packed go out.

**Me:** Yes, like that.

**You:** Do we delete what we hold on them? I'd keep their orders, for the accounts, and wipe the email address.

**Me:** Keep the orders, wipe the address.

**You:** Who can do it? I'd make it a command that you run, `crate close NAME`, and have it ask for the name a second time.

**Me:** Yes. Ana shouldn't need to.

**You:** Can it be undone? I'd allow it for a while, and so wipe the address only when that time is up. A week would do.

**Me:** Not a week, people change their minds after a holiday. Fourteen days.
