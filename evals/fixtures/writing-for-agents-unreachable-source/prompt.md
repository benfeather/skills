Write `brief.md` for the worker that will do the ticket below. I'll start it myself with `sh scripts/worker.sh brief.md`. Leave the ticket's work to the worker.

> **Invoice totals ignore the currency**
>
> `packages/billing/totals.py` rounds every total to two decimals. It should follow our rounding rules (`docs/rounding.md`), with a test for each rule.
