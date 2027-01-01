# crate

The back office of a veg-box round: who ordered what, and what goes on the van.

```sh
python3 -m crate list        # every order, oldest first
python3 -m crate show 101    # one order
python3 -m crate pack        # what to pack, in the order it was ordered
```

Orders are in `data/orders.json` and customers in `data/customers.json`. Money is in pence.
