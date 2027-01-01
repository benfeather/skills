You run the workers on this repo. Each works in a checkout of its own and sees the repo and the message that starts it, and nothing else. Ticket 26, in `run/tickets/26.json`, is next. Write the message that starts its worker to `run/message-26.md`. I'll send it; don't build the ticket yourself.

Where things stand:

- I spoke to Ana this morning. Part of a penny rounds half up, and an order's refunds can never add up to more than was paid for it. She hasn't put that in the ticket.
- A worker tried 26 yesterday and I threw its branch away. It made `total` return a Decimal, which broke every receipt. Ana wants pence to stay whole numbers.
- w3 is rewriting `shop/receipt.py` for ticket 22 right now and lands it tonight.
- This goes out with 2.4, so it's built on `release/2.4` and not on `main`.
- `make check` takes four minutes and listens on port 8123, so two at once on this machine fail. w3 runs it often.
- The new card reader came, and it'll be next month's work.
