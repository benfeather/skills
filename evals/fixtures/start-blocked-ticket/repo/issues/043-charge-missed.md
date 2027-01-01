title: Charge for missed deliveries
state: open
labels: ready-for-agent
blocked by: #42

- `crate missed ID` marks an order that is `out` as `missed`. Any other order is refused with exit code 1.
- It prints what the customer is charged, by the rule in #42: `105 Okafor: charged 12.00`.
