# till

Prices an order at the counter.

- `src/`: the code.
- `build.sh`: joins `src/` into the one file `dist/till`.
- `check.sh`: runs every test.
- `release.json`: the next release. When `ready` is true at 18:00, the shop's server copies `dist/till` from `main` to every till.
