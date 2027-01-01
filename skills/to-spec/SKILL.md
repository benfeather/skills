---
name: to-spec
description: Writes the spec for a settled design and publishes it as one issue on the project's tracker, without a new interview. Use when the user asks for a spec, a PRD or a write-up of what was agreed.
---

Write the spec for what this conversation settled and publish it as one issue on the project's tracker. Do not reopen the design interview: what the conversation left open stays open in the spec.

The spec is a brief. Tickets are cut from it, and each builder starts from it without this conversation and with nobody to ask. So from the spec alone a builder can tell what is true when the work is done and what that serves. They can tell when it is done: each claim is a sentence the user would recognise, with how to observe it and what result shows it, and the work is done when every claim is observed. They can stay in bounds, from the constraints the user set, what must keep working, what is out of scope, and each action that waits for the user. They can judge a case nobody foresaw, because each decision has its reason beside it. And they can tell what the user agreed apart from the choices that are yours, so the user can overrule yours at a glance.

Carry over what the conversation learned that a builder would otherwise rediscover: known pitfalls, the files where the work starts, and the skills to load, each by name: for work that changes code, `coding-standards` and `verify` among them, and `testing` where it changes tests. Beyond that, leave how to build it to the builder, except where the conversation decided it. The spec's form, order and length are your judgement.

An interview ends on a destination, claims and constraints the user confirmed, and on its fog. Carry those in as confirmed, or where its record came unconfirmed because the user could not answer, as still theirs to confirm. Otherwise draw them from what the user agreed in the conversation.

The user will not have said everything. What you supply depends on whose decision it is:

- **Yours**: how a claim is observed where the user gave no way, and a detail that follows from what was agreed and changes no behaviour the user asked for. Decide it and list it among your choices.
- **The user's**: a product decision the conversation never reached, such as what a person sees, what data is kept or deleted, or what is in scope. Keep it open, with your recommended answer, what waits on it and what would settle it.

**Fog** is a question the conversation itself raised and ended without settling. Keep each one open in the same way. A conversation that settled everything leaves no fog, and the spec then has no list of it. A doubt of your own about how to build it is not fog: settle it among your choices.

The conversation or the project's instructions name the tracker and its labels; with neither, it is GitHub issues through `gh`. The spec is not a builder's ticket, so it does not take the label that marks work ready for an agent, such as `ready-for-agent`. Before publishing, load the `contribute` skill and pass its gate.

Give the user the issue's link with your choices and what is still open, the parts they may want to change. Then wait for their reply, so they can overrule a choice before tickets copy it. Load the `to-tickets` skill straight away only when the user asked for tickets or the build, or cannot answer.
