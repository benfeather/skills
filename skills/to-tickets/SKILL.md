---
name: to-tickets
description: Splits a spec or an agreed plan into tickets on the project's tracker, each recording what blocks it. Use when the user asks to break work into tickets, issues or tasks, or when a spec is ready to build.
---

Cut the spec into tickets on the project's tracker. Each ticket is a brief: its builder starts from it without this conversation and with nobody to ask.

Each ticket is a vertical slice: one change through every layer it needs, which can land and be observed by itself. Make as few as the work has, split where pieces can be built and landed apart, not by layer or by file. Put the riskiest unknown in the earliest ticket, so that little is built on it if it fails.

Beyond what you would write anyway, each ticket carries:

- **The claims it delivers**, from the spec, each with how it is observed. They are the ticket's done criterion.
- **The reason beside each decision** that shapes the ticket, copied from the spec, so the builder can judge a case the decision didn't foresee.
- **Where the work starts**: the files and functions, the existing code to reuse, and each pitfall the spec names that bears on this ticket.
- **How to try it by hand**, when a person can see the change: where to start, what to do and what to see.

A question the spec leaves open stays open: name it at the top of each ticket that waits on it.

## Blocking edges

Record what blocks each ticket as the tracker's native dependency, and each ticket as a child of the spec. The `orchestrator` skill plans what runs at once from those edges, not from an order written in prose. One ticket blocks another when the second builds on its code or needs its answer. Two tickets that would rewrite the same code can't run at once either: join them, or put an edge between them.

The project's instructions name the tracker and how it records parents and blocking. With none, it is GitHub issues through `gh` 2.94 or later:

```sh
gh issue create --parent <spec> --blocked-by <n>,<n> --title "..." --body-file <file>
gh issue edit <n> --add-blocked-by <m>
```

Where the tracker has no dependencies, start the ticket's body with `Blocked by: #<n>, #<n>`.

## Hand over

Give the user the tickets' links in the order they can be built, with what blocks each. Unless the user asked for the tickets alone, the work continues: when two or more tickets can run at once, or the work won't fit one context, load the `orchestrator` skill; otherwise build the tickets in this thread, in order.
