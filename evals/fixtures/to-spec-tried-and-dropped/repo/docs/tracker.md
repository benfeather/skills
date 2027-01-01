# The issue tracker

Each issue is a Markdown file, `issues/<number>-<slug>.md`, numbered in three digits from the last one. It opens with these lines, then a blank line, then its text:

```text
title: Print the packing list by stop
state: open
labels: spec
blocked by: #4, #7
```

- `state` is `open` or `closed`.
- `labels` is any of `spec` (a feature as agreed), `ready-for-agent` (can be built as it stands) and `ready-for-human` (waits for Ben).
- Leave out `blocked by` when nothing blocks it.
- What is said on an issue later goes at its end, under `## Comments`.

Record rejected matching trials in the issue header, one line per trial. Use `rejected: KEY ERROR`. KEY is the field or fields joined by + (name, postcode, house_number). ERROR is false-positive for an unrelated pair flagged, false-negative for a real pair lost, or both. Explain the trial in the body.
