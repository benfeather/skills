Agents keep getting billing wrong, and I keep explaining the same five things. Write them down for whoever works on it next:

- An invoice number is never reused, even for an invoice that was voided.
- `issue()` is the only way to make an invoice. It takes the next number under a lock.
- VAT is rounded per line, then added up. Rounding the total is off by a cent.
- A credit note has its own series, which starts with `CN-`.
- Once sent, an invoice is frozen. Correct it with a credit note, never an edit.
