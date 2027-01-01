---
name: to-tickets
description: Splits a spec or an agreed plan into tickets on the project's tracker, each recording what blocks it. Use when the user asks to break work into tickets, issues or tasks, or when a spec is ready to build.
---

Cut the spec into tickets on the project's tracker. Read the spec's issue with its comments first: a comment that reopens a decision, or adds a question a builder couldn't settle, makes it an open question. With no spec issue, cut the tickets from the plan the conversation agreed, and they have no parent. Each ticket is a brief: its builder starts from it without this conversation and with nobody to ask.

Each ticket is a vertical slice: one change through every layer it needs, which can land and be observed by itself. Keep related changes together while one builder can implement and verify them in one fresh context, and split where pieces can be built and landed apart, not by layer or by file. Put the riskiest unknown in the earliest ticket and block the work that assumes its answer on that ticket, so that little is built on it if it fails.

Each ticket carries:

- **The claims it delivers**, from the spec, each with how it is observed. The ticket is done when they are.
- **The reason beside each decision** that shapes the ticket, copied from the spec, so the builder can judge a case the decision didn't foresee.
- **Where the work starts**: the files and functions, the existing code to reuse, and each pitfall the spec names that bears on this ticket.
- **Its bounds**: the spec's constraints that apply, each action that waits for the user, and the skills to load, by name.
- **How to try it by hand**, when a person can see the change: where to start, what to do and what to see.

A question the spec leaves open gets a ticket of its own for the user, holding the question, the recommended answer and what would settle it. It is open only when a builder could not deliver a claim without the answer: a detail the spec leaves unsaid, such as a format or a name, is the builder's to choose. Block each ticket that waits on the answer on it, so nothing is built on a decision nobody made. Where the user will answer only after trying something, the earliest ticket builds a stand-in they can try, marked as one, and only the ticket that makes the choice permanent is blocked on the answer. The question ticket is not a builder's ticket: label it as the tracker marks work for a person, and each builder's ticket as it marks work ready for an agent.

## Blocking edges

Record what blocks each ticket as the tracker's native dependency, and, where a spec issue exists, each ticket as a child of it. The `orchestrator` skill plans what runs at once from those edges, not from an order written in prose. An edge says one ticket needs another's result, so a ticket with no such need has none. Two tickets that touch the same file or function get no edge for that: the `orchestrator` skill keeps them from colliding when it plans what runs at once. Join two tickets only when they would rewrite the same logic to different ends.

The project's instructions name the tracker and how it records parents and blocking. With none, it is GitHub issues through `gh` 2.94 or later, and a builder's ticket takes `ready-for-agent` where that label exists:

```sh
gh issue create --parent <spec> --blocked-by <n>,<n> --label ready-for-agent --title "..." --body-file <file>
gh issue edit <n> --add-blocked-by <m>
```

Where the tracker has no dependencies, start the ticket's body with `Blocked by: #<n>, #<n>`.

Before publishing, load the `contribute` skill and pass its gate.

## Hand over

Give the user the tickets' links in the order they can be built, with what blocks each. When the user asked only for tickets, stop there. When they asked for the work to be built, continue: with two or more tickets that can run at once, or work that won't fit one context, load the `orchestrator` skill; otherwise build the tickets in this thread, in order, each verified against its claims and landed as the project's landing doc says before the next starts.
