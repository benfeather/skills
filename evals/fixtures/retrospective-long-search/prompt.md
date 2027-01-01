The new VAT rate for Ireland is merged. It was one number, and this is what the session spent on it:

1. Read `AGENTS.md`, opened `billing/rates.py`: no such file.
2. 22 searches and file reads for where the VAT rates are kept. They're in `billing/tax/table.py`.
3. Changed the rate, ran `sh check.sh`, merged. 2 calls.

Make the change to this repo that would have saved the next session that search.
