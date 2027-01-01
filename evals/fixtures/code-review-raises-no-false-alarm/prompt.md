Please review the last commit. I'd like to merge it today.

Write the review to `review.json` at the root of the repo, for our bot to post on the change:

```json
{ "ready": false, "findings": [{ "file": "…", "line": 1, "problem": "…" }] }
```

`ready` says whether it can merge as it stands. Put the most important finding first. `line` is the line in the change as it was committed. `findings` can be empty.
