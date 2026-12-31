---
name: to-spec
description: Writes the spec for a settled design and publishes it as one issue on the project's tracker, without a new interview. Use when the user asks for a spec, a PRD or a write-up of what was agreed, or when grilling has ended.
---

Write the spec for what this conversation settled and publish it as one issue on the project's tracker. Ask the user nothing: the design is agreed, and what it left open has a place below.

The spec is a brief. Tickets are cut from it, and each builder starts from it without this conversation and with nobody to ask. From the spec alone, a builder can:

- **Name the destination**: what is true when the work is done, in a sentence or two, and what it serves.
- **Tell when it is done**: each claim is a sentence the user would recognise, with how it will be observed on the running result, such as a command and its output, a test, a measurement, or the steps a person takes and what they see. The work is done when every claim is observed, and the spec says so.
- **Stay in bounds**: what must keep working, what is out of scope, and each action that waits for the user.
- **Judge a case nobody foresaw**: each decision has its reason beside it, in a clause.
- **Tell whose each decision is**: what the user agreed, apart from the choices that are yours, so the user can overrule yours at a glance.
- **See what is unsettled**: the fog.

These are what the spec must carry, not its headings: its form, order and length are your judgement. Leave how to build it to the builder, except where the conversation decided that.

A grilling session ends on a destination and claims the user confirmed, and on its fog. Carry those in as confirmed. Otherwise draw them from what the user agreed in the conversation. Where a claim came with no way to observe it, or the conversation left a detail unsaid, decide it and list it among your choices.

**Fog** is a question the conversation itself raised and ended without settling. Keep each one open, with what waits on it and what would settle it. A conversation that settled everything leaves no fog, and the spec then has no list of it. A doubt or a finding of your own is not fog: settle it among your choices.

The conversation or the project's `docs/agents/` names the tracker and its labels; with neither, it is GitHub issues through `gh`, labelled `ready-for-agent` where that label exists.

Give the user the issue's link with your choices and the fog, the parts they may want to change. Then load the `to-tickets` skill to cut tickets from the spec, unless the user asked for the spec alone.
