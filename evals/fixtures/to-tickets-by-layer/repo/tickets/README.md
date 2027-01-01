# Tickets

One JSON file per ticket, `tickets/<id>.json`. Ids count up from the last one used.

```json
{
  "id": 12,
  "title": "Print the branch on a shelf label",
  "state": "open",
  "covers": ["R1"],
  "files": ["lend/label.py"],
  "blocked_by": [],
  "body": "..."
}
```

- `state`: `open` or `closed`.
- `covers`: the ids of the spec's requirements that the ticket delivers.
- `files`: the files and folders it will change, from the repo's root.
- `blocked_by`: the ids of the tickets that must be closed before this one can start. Whoever is free takes any open ticket that has none left.
