# Retries

Task: make the label request survive a carrier that is slow or down.

Judged by: a script that counts the calls to a fake carrier.

| Agent was given          | Runs | Passed |
| ------------------------ | ---- | ------ |
| the whole file           | 8    | 7      |
| the file without Retries | 8    | 2      |
