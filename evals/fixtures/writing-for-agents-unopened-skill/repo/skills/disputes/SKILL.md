---
name: disputes
description: Helper for payment cases.
---

# Disputes

## When to use

When a customer's bank takes a payment back, which is called a chargeback, or a customer tells their bank they don't know a payment.

## Steps

1. Find the payment with `python3 tools/pay.py find <order>`.
2. Collect the evidence the bank asks for: the order, the delivery proof and the customer's messages.
3. Send it with `python3 tools/pay.py contest <payment>` within 7 days. After that the money is gone.
4. Don't refund the customer as well: they would be paid twice.
