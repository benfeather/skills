---
name: writing-for-humans
description: Writes the documents people consult to answer a question, such as READMEs, ADRs, guides and reference pages. Use when writing, editing or reviewing documentation that a person will read.
---

# Writing for humans

Other skills own what sits next to the page:

- Text an agent takes instructions from belongs to the `writing-for-agents` skill. When a document has both readers, that skill covers the instructions agents must follow and this one covers the material people consult.
- Whether a decision gets an ADR, and what the ADR records, belongs to the `domain-modeling` skill.
- An issue, a comment or a pull request sent to a tracker belongs to the `contribute` skill.

## Keep the kinds of document apart

A lesson, a procedure, reference and explanation serve different readers. Separate them, by section or by page, when mixing them makes an answer harder to find: the person looking up a flag should not read past the lesson to reach it.

A README says what the project is, gets the reader to a first working run and links to the rest.

## Lead with what the reader came for

The reader arrives with a question, often from a search and into the middle of the page. Put the command, the value or the decision first, then the context needed to understand it.

Name each heading for the question its section answers, in the words the reader would search for.

## Write for a reader who arrives cold

- Define or link a term where the page first uses it. The reader has not read the page before this one.
- Use one name for each thing, spelled as the code spells it. A second name reads as a second thing, more so in translation.
- The reader may be reading in a second language or through a translation tool. Write literal sentences, and make each "it" and "this" point at one named thing.

## Write instructions as steps

Number the steps and give each one action. Show the command as the reader types it and mark every part they must replace. After it, say what they should see, so they know the step worked. Put a condition or a warning before the step it guards, because the reader acts as they read.

## Write sentences that belong to this document

Replace each generic claim with the fact that makes it useful (the name, the number, the command, the consequence), or delete it.

## Check it against the repository

Before the document ships:

- Run each example with concrete inputs, in a scratch directory where it writes anything. Prefer the project's own documentation check where it has one. For a command that deletes or overwrites existing data, publishes, deploys, spends money or needs credentials, ask the user first, or leave it unrun and say so.
- Check that paths described as existing exist and that links resolve.
- Check each claim about behaviour against the code or a run, not against memory or the document's previous version.
- For counts, file trees and pasted output, give the command that regenerates them, or leave them out. They go stale first.

When editing an existing document, check the sections you change and report stale content you notice elsewhere.

Tell the user which commands and claims you could not check, and why. When the document closes out a piece of work, then load the `verify` skill for the handoff. When `verify` loaded this skill for its handoff, keep that skill's format and apply only the prose guidance here.
