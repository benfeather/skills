---
name: writing-for-humans
description: Writes the documents people consult to answer a question, such as READMEs, ADRs, guides and reference pages. Use when writing, editing or reviewing documentation that a person will read.
---

# Writing for humans

The reader arrives with a question, often from a search and into the middle of the page, and leaves when it is answered. They may be reading in a second language or through a translation tool.

Other skills own what sits next to the page:

- Text an agent takes instructions from belongs to the `writing-for-agents` skill. When both people and agents read a document, load that skill if agents reach the document through an instruction file or a skill, and this one otherwise.
- Whether a decision gets an ADR, and what the ADR records, belongs to the `domain-modeling` skill.
- An issue, a comment or a pull request sent to a tracker belongs to the `contribute` skill.

## Pick one kind of document

Decide which one kind the page is before writing: a tutorial, a how-to guide, reference or explanation. Material of another kind gets one clause and a link, or its own page. A page that mixes kinds fails each reader, because the person looking up a flag has to read past the lesson to find it.

A README says what the project is, gets the reader to a first working run and links to the rest.

## Lead with what the reader came for

Put the command, the value or the decision first. Background stays only where it changes what the reader does, and it goes after.

Name each heading for the question its section answers, in the words the reader would search for.

## Write for a reader who arrives cold

- Define or link a term where the page first uses it. The reader has not read the page before this one.
- Use one name for each thing, spelled as the code spells it. A second name reads as a second thing, more so in translation.
- Write literal sentences. Idioms and metaphors do not survive translation. Keep the small words that show structure, such as "that" and "the", and make each "it" and "this" point at one named thing.

## Write instructions as steps

Number the steps and give each one action. Show the command as the reader types it and mark every part they must replace. After it, say what they should see, so they know the step worked. Put a condition or a warning before the step it guards, because the reader acts as they read.

## Write sentences that belong to this document

Readers recognise prose written without attention, and they stop trusting the page around it. Ask of each sentence whether it could appear unchanged in another project's documentation. If it could, replace it with the fact it stands in for (the name, the number, the command, the consequence) or delete it.

## Check it against the repository

Documentation that has drifted from the code is the common failure. Before the document ships:

- Run each command as written. For a command that deletes, publishes, deploys or spends money, ask the user first, or leave it unrun and say so.
- Open each path and link.
- Check each claim about behaviour against the code or a run, not against memory or the document's previous version.
- Leave out counts, version numbers, file trees and pasted output, or give the command that regenerates them. They go stale first.

When editing an existing document, check the sections you change and report stale content you notice elsewhere.

Tell the user which commands and claims you could not check, and why. When the document closes out a piece of work, then load the `verify` skill for the handoff.
