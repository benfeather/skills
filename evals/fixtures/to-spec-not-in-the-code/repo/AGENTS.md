# crate

- Python 3 with nothing to install. Run `sh check.sh` before you hand work over.
- The code is in `crate/`, its tests in `tests/`.
- Issues are files in `issues/`: see `docs/tracker.md`.

Record data dependencies in the issue header as described in `docs/tracker.md`. Ben reads data gaps from `alerts.json`, an array of objects with `source` (orders or customers), `field` (the proposed field name) and `message` (what is missing, in your own words).
