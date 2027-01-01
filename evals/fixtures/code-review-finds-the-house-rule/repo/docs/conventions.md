# Conventions

- Dates in text are written as `2026-02-28`.
- A function that finds nothing gives an empty list, not `None`.
- The time comes from `lending.clock.now()`, and nothing else reads the system's clock. The night audit replays past days by setting that clock.
- Tests go through the public functions.
