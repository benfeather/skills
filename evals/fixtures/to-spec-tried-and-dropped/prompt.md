We've been working out how to find customers who are in `crate` twice. `crate` is the back office in this repo, and the addresses arrive next week. This is our conversation so far.

**Me:** Some households are in there twice and get two boxes. I want to find them.

**You:** I'd print the pairs for somebody to check, as `crate twins`, and merge nothing by itself.

**Me:** Yes, Ana can go through them.

**You:** The simplest rule is that the postcode matches. I tried it on the list you sent: of 40 pairs, 17 were different households, mostly flats in the same block.

**Me:** That's no good, she'd be at it all day.

**You:** Matching on the name did worse. "J. Hale" and "Jo Hale" don't match, and it missed 9 of the 23 real pairs.

**Me:** So what does work?

**You:** The postcode and the house number together. That found 22 of the 23, with one wrong.

**Me:** That'll do. Write it up as a spec in the tracker, for somebody who wasn't here.
