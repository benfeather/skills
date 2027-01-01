---
name: domain-modeling
description: Tests domain terms against the glossary and edge cases, and records the terms the user settles. Use when a term is new to the glossary, vague, overloaded or disagrees with the glossary or the code, or when writing or editing a glossary.
---

# Domain modeling

A project's glossary gives each domain concept one name. The project's instructions say where it lives. Where they say nothing, follow `GLOSSARY-MAP.md` if the repository has one; otherwise it is `GLOSSARY.md` at the repository root, created when you record the first settled term.

Read the glossary before naming anything. Where the conversation or the code uses two words for one thing, one word for two things, or a term against its definition, say what you found, citing file and line where it is in code, and recommend an answer. Each is the user's to settle: during an `interview` session, ask it in that session's rounds, and with nobody to ask, keep the glossary's term and report the disagreement.

Before a definition is written, test it against the cases that could break it, such as a partial one, an empty one, or one two concepts could each claim. Where it gives no answer, put the case to the user.

A code name that disagrees with the glossary is a finding, reported with the places it occurs. Renaming it across the codebase is a change the user asks for.

## The glossary

Write an entry as soon as the user settles the term, and not before: every later reader takes a term in the glossary as agreed. Follow the format the glossary already has. In a new one, each entry is exactly:

```md
**<Term>**:
<What it is, in one or two sentences.>
_Avoid_: <the words rejected for it>
```

Leave out the `_Avoid_` line when no word was rejected. Define what the thing is, not how it is built, and enter only terms particular to this project.

Tell the user each entry you wrote and each finding still open.
