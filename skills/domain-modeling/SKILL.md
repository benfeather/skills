---
name: domain-modeling
description: Tests domain terms against the glossary and edge cases, and records the terms the user settles. Use when a term is new to the glossary, vague, overloaded or disagrees with the glossary or the code, or when writing or editing a glossary.
---

# Domain modeling

A project's glossary gives each domain concept one name. Write an entry as soon as the user settles the term, during an interview too: a later pass records what the code ended up doing, not what was agreed.

The project's instructions say where it lives. Where they say nothing, follow `GLOSSARY-MAP.md` if the repository has one, which names each context's glossary. Otherwise it is `GLOSSARY.md` at the repository root. Create it when you record the first settled term.

## Terms

Read the glossary before naming anything, then test the terms the conversation and the code use:

- **Two words for one thing.** One becomes the term and the others are listed as avoided.
- **One word for two things.** Split it. A generic noun such as action, event, status or type that would mean two things in one glossary takes the concept that owns it: `Message Action` and `Billing Action`, not `Action`.
- **A use that disagrees with the glossary's definition**, in what the user says or in a name in the code.
- **A statement the code contradicts.** When the user says how something works, check that the code agrees.

Before a definition is written, test it against the boundary cases that could plausibly break it, such as a partial one, an empty one, one that two concepts could each claim, or one after the thing has ended. Where the definition gives no answer, or one the user may not accept, put the case to the user and word the definition from their answer.

Each of these is the user's to settle. Say what you found, citing file and line where it is in code, and recommend an answer. During an `interview` session, ask it as a question in that session's rounds. With nobody to ask, keep the glossary's term and report the disagreement.

A code name that disagrees with the glossary is a finding, reported with the places it occurs. Renaming it across the codebase is a change the user asks for, not part of recording a term.

## The glossary

Add or change an entry once the user has settled the term, and not before: every later reader takes a term in the glossary as agreed.

Follow the format the glossary already has. In a new one, each entry is exactly:

```md
**<Term>**:
<What it is, in one or two sentences.>
_Avoid_: <the words rejected for it>
```

Leave out the `_Avoid_` line when no word was rejected.

- Define what the thing is, not how it is built. File names, types and mechanisms belong to the code and go stale here.
- Enter only terms particular to this project. A general programming term needs no entry however often the project uses it.
- A project with one glossary per bounded context can give a word a different meaning in each. Put an entry in the glossary of the context it describes.

## Hand back

Tell the user each glossary entry you wrote and each finding still open. Then return to the skill that loaded this one.
