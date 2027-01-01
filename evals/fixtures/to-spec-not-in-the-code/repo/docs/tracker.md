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

For a report, list the fields its calculations need in the issue header. Use `requires:` for existing fields and `missing:` for fields the source lacks, each as a comma-separated list of source.field names, e.g. `requires: orders.customer, orders.box`.
