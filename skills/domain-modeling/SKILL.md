---
name: domain-modeling
description: Tests domain terms against the glossary and edge cases, and records settled terms and hard-to-reverse decisions. Use when a term is vague, overloaded or disagrees with the glossary or the code, or when a decision needs an ADR or changes one.
---

# Domain modeling

A project's glossary gives each domain concept one name, and its architecture decision records (ADRs) keep the reasons the code can't show. Write both in the same change as the work that settled them: a later pass records what the code ended up doing, not what was agreed.

The project's instructions say where they live. Where they say nothing, follow `GLOSSARY-MAP.md` if the repository has one, which names each context's glossary and ADR folder. Otherwise the glossary is `GLOSSARY.md` and the ADRs are in `docs/adr/`, both at the repository root. Create each when it first has something to hold.

## Terms

Read the glossary before naming anything, then test the terms the conversation and the code use:

- **Two words for one thing.** One becomes the term and the others are listed as avoided.
- **One word for two things.** Split it. A generic noun such as action, event, status or type that would mean two things in one glossary takes the concept that owns it: `Message Action` and `Billing Action`, not `Action`.
- **A use that disagrees with the glossary's definition**, in what the user says or in a name in the code.
- **A statement the code contradicts.** When the user says how something works, check that the code agrees.

Before a definition is written, test it against the boundary cases that could plausibly break it, such as a partial one, an empty one, one that two concepts could each claim, or one after the thing has ended. Where the definition gives no answer, or one the user may not accept, put the case to the user and word the definition from their answer.

Each of these is the user's to settle. Say what you found, citing file and line where it is in code, and recommend an answer. During a `grilling` interview, ask it as a question in that interview's rounds. With nobody to ask, keep the glossary's term and report the disagreement.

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

## ADRs

Read the ADRs that bear on a decision before treating it as settled, and put any conflict to the user.

Write an ADR for a decision that replaces no existing ADR only when it is all three:

1. **Hard to reverse**: undoing it would take a migration, coordinated changes or breaking a commitment.
2. **Surprising**: the code hides the constraint, so a plausible alternative looks better to someone reading it.
3. **A real trade-off**: an alternative was considered and rejected for a reason.

With any one missing, write none: a cheap choice gets reversed, an unsurprising one needs no explanation, and without an alternative there is nothing to record. A decision that passes all three gets its ADR in the same change, whether or not anyone asked for one.

An ADR records a decision the user made. A choice of your own that passes all three is theirs to make: put it to them before building on it. With nobody to ask, report it as open and record nothing.

Number the file one past the highest ADR in the folder, starting at `0001-<slug>.md` when there are none. It needs only this:

```md
# <The decision, as a statement>

<One to three sentences: the situation, what was decided, and why this over the alternative that was rejected.>
```

Add a section only for what would stop a later reader undoing the decision by mistake, such as a constraint outside the code or a consequence that is not obvious. For how the prose reads, load the `writing-for-humans` skill.

An ADR records what was decided at the time, and other documents cite it by number. Correct a typo or a link in place. When the decision itself changes, whether or not the new one passes the three tests, write a new ADR that names the one it replaces and says what changed, and add one line under the old one's title: `Superseded by [<number>](<file>).` Leave the rest of the old one as it was.

## Hand back

Tell the user each glossary entry and ADR you wrote, by path, and each finding still open. Then return to the skill that loaded this one.
