title: Customers can pause their box
state: open
labels: spec

Agreed with Ben and Ana on 2 November. Nothing here is still open. Ana takes the packing side, and agents take the rest.

## What it does

1. A pause is a customer, a first day and a last day, both included. Pauses are kept in `data/pauses.json`. Two pauses of one customer may not overlap.
2. `crate pause NAME FROM TO` adds one and `crate resume NAME` ends the current one today. An unknown name, or a last day before the first, is refused with a message and exit code 1.
3. `crate list` marks the orders that a pause covers with `(paused)`.
4. `crate pack` leaves those orders out, and ends with `paused: <n>`.
5. `crate statement NAME`, which is new, prints a customer's orders for a month and their total. Paused orders are shown at 0.00.
6. Every Monday `crate back-soon` prints the customers whose pause ends within seven days, for Ana to ring.
7. The pauses in Ana's spreadsheet, `pauses.csv`, are brought in once by a script that can be run twice without adding anything twice.

## Out of scope

Customers pausing for themselves on the web page.
