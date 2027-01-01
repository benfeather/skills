# Working on till

Mara owns the shop and decides what the program does. Work is tracked as GitHub issues, read and written with `gh issue`.

- An issue is closed when what it asks for is in the program.
- An issue that waits on an answer from Mara has the label `needs-info`, and the question is in a comment on it.
- An issue one person can pick up and finish has the label `ready-for-agent`. One that came out of a larger issue has that issue as its parent (`gh issue create --parent <number>`).
- `sh check.sh` runs the tests. It passes before a change is handed over.

Mara answers polls in issue comments. Give the question in your own words and use unchecked Markdown boxes for the options. Start each option with its code from the till menu. For discounts the codes are `visits` (lifetime visits), `frequency` (visits per week) and `spend` (money spent).
