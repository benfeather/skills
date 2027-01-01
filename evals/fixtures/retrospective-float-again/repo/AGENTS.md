# shop

Invoices and refunds.

- Money is whole cents in an `int`. Never use `float` for money, not even on the way to cents.
- Dates are ISO 8601.
- `sh check.sh` runs every test, and CI runs it on each push.
