---
name: start
description: Places a task on the workflow, from a rough idea to the ready-to-test handoff, and names the skill for the step it has reached. Use when the user types /start.
disable-model-invocation: true
---

# Start

Find the step the task has reached, tell the user which step it is and what puts it there, then load that step's skill and follow it. When the workflow continues past that skill, follow the order below.

Judge the step from what exists (the conversation, the issue and its tickets, the branch), not from the verb in the request: a request to build something whose design still has an open decision the rest depends on is at step 2. Go only as far as the user asked: a request for a plan, a spec or tickets ends with that step, and a question about where the work stands gets an answer and no work.

A settled change the user can state in one sentence skips the planning and the tickets: make it, using any side path that applies, then load the `verify` skill.

## The workflow

1. A rough outline of an idea or feature: you are here; continue at step 2.
2. An idea, plan or decision is not settled: `interview`.
3. A design question that trying alternatives would settle: `prototype`, then back to the interview with the result.
4. The interview has returned its record, confirmed or not, and it is not written down: `to-spec`.
5. A spec has no tickets: `to-tickets`.
6. Tickets are ready to build: build sequential tickets in this thread, when they fit in its context, each verified against its claims and landed as the project's landing doc says before the next starts. For tickets that can run in parallel, or work that won't fit, `orchestrator`.
7. The work is built: `audit-comments`, over the diff.
8. The comments are audited, or the user asked only for a review: `code-review`, by a fresh agent when you wrote the change.
9. Then `retrospective`.
10. Then `verify`, for the handoff.

## Side paths

- A bug, a failure or a slowdown: reproduce it with a failing check before you fix the cause.
- Writing or changing a test: `testing`.
- Code that is hard to change or test: `codebase-design`.
- Writing or editing a skill, `AGENTS.md`, `CLAUDE.md`, a prompt or a brief: `writing-for-agents`.
- Auditing instruction text for rules a check could hold: `audit-prose`.
- A domain term or the glossary: `domain-modeling`.
- A README or other document people consult: `writing-for-humans`.
- Filing an issue, posting a comment or opening a pull request on GitHub, a fix sent upstream included: `contribute`.
- An orchestrated run to resume: `orchestrator`.
- An orchestrated run must pause at a session or usage limit: `wrap-up`.
