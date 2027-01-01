---
name: writing-for-agents
description: Writes and edits the text agents take instructions from, such as skills, AGENTS.md, CLAUDE.md, prompts and briefs for subagents. Use when creating, editing, shortening or reviewing a skill, an instruction file, a prompt or a brief.
---

# Writing for agents

Instruction text costs context on every run, and current models follow it more literally than its author expects. Write the least that changes what the agent does.

When the document is a skill, also read [references/skills.md](references/skills.md) for frontmatter, descriptions, size limits and what differs between Claude Code and Codex. For a document people consult, such as a README, load the `writing-for-humans` skill instead.

## Ask first whether a check can hold it

Before you write a rule, try to hold it somewhere stronger, in this order: the shape of the code, so the wrong thing is hard to do, then a type, a lint whose error names the fix, a test, a script. Build the check and leave the rule out. A check allows or blocks every time, while an instruction can be forgotten or misapplied. Prose is for judgement that no check can make.

Treat a correction from one session the same way. Agents apply a written correction as a hard rule far beyond its case, so write one down only for a failure that came back.

## Keep a sentence only if it changes behaviour

Write from the document's purpose, not from its previous text. For each sentence ask whether a current model would get this wrong without it. If not, delete the whole sentence.

Worth its place:

- A fact about this environment that defies a reasonable guess.
- The exact command or script for fragile work, where only one sequence is safe.
- A gate on a named irreversible action, such as deleting data, publishing or force-pushing.
- What done looks like, in a form the agent can check.
- The step that opens a file whose rules the agent must follow and would otherwise act without.

Not worth it:

- What the model already knows or does unprompted, including "double-check your work".
- Step-by-step method for work that needs judgement. State the outcome, the constraints and how to verify.
- What one command or file already says, such as the scripts in `package.json`, the directory layout or `--help` output. The copy goes stale.
- History, dates, issue numbers and words like "now" or "no longer".
- A numeric cap on output. Word and item caps made reviewers drop real findings.
- A rule stated twice. When two texts disagree, the model tends to follow the more cautious one.

The exception is text that guards an irreversible action: keep it until a test case shows the cut is safe.

## Wording

- Write calm, scoped sentences. A model can apply "never" everywhere and treat capitals as a reason to over-apply. Write "ask before deleting files", not "never delete files", and say how far a rule reaches.
- Give a one-clause reason where the reader must judge a case the rule did not foresee.
- Say what to do. Naming a behaviour to forbid it can make it more likely. Keep a prohibition for a real constraint, with its reason.
- Give one default and one way out, not a menu.
- Use an example for output whose format must be exact, and say whether it is strict. A single example gets copied in length and tone, so for anything else give several or none.
- In text that ships to other people, say "the user" and name no model and no tier of models: names go stale and other people run other models. Where the text must pick a model, give the order: the user's stated choice, then the project's `docs/agents/models.md`, then the cheapest model and effort that does the task well. Who the user is, their repositories and where their issues go belong in the user's own instruction file.
- Where the work continues in another skill, name it: "then load the `verify` skill".

## AGENTS.md and CLAUDE.md

These load in every session, so each line taxes every task. They hold what every task needs and the code cannot show: a sentence on what the project is, non-standard commands, gotchas, and rules that must hold in every session, since a skill's rules hold only while it is loaded.

Push the rest into documents the file links to. The link's wording decides whether the agent opens the target, so state the condition: "Read `docs/schema.md` before changing a table". Leave out a summary of the target, because the agent works from the summary and skips the file.

Keep one source: a `CLAUDE.md` that contains only `@AGENTS.md`. Codex stops reading the `AGENTS.md` chain at 32 KiB by default.

## Prompts and briefs

A prompt or a brief for a subagent is read by an agent that has none of your conversation, so it carries what a skill can leave to context: the goal and what it serves, what done looks like in a form the agent can check, the constraints (the files it may change, the actions that wait for the user), and what to send back. Leave out how to do the work. Name the skills to load and the files to read by path.

## Test the text

Test a passage that was written after a failure, or whose cut is contested, with `skill-evals` where the project has it: a case taken from the real failure, controls where the right action is ordinary work, and several runs in fresh contexts against the previous text and against no text. To cut or prune existing instruction text, load the `audit-prose` skill and use its comparison.
