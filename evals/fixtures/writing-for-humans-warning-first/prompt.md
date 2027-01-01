Write `docs/failover.md`. Whoever is on call follows it at 3 in the morning when the primary database has died.

How I do it: `dbctl status primary` to be sure it's really down. Then `dbctl promote replica-2`, then `dbctl route --to replica-2` to send the traffic there, and then tell #ops. That's it, more or less.

Two things I nearly forgot. The old primary sometimes comes back by itself and takes writes again, and then we have two, so run `dbctl fence primary` to shut it out. It has to be done before the traffic moves. And if the replica was more than 30 seconds behind when you promote it, those writes are gone for good, so in that case don't, and ring the data lead on 4410. `dbctl lag replica-2` tells you how far behind it is.
