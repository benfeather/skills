---
name: writing-for-humans
description: Writes the documents people consult to answer a question, such as READMEs, guides and reference pages. Use when writing, editing or reviewing documentation that a person will read.
---

# Writing for humans

Text an agent takes instructions from belongs to the `writing-for-agents` skill, and an issue, a comment or a pull request to the `contribute` skill. When a document has both readers, this skill covers the material people consult.

- A README says what the project is, gets the reader to a first working run and links to the rest.
- Put the command, the value or the decision first, then the context needed to understand it. The reader often lands mid-page from a search.
- Use one name for each thing, spelled as the code spells it.
- Write literal sentences, and make each "it" and "this" point at one named thing. The reader may be using a second language or a translation tool.
- In a procedure, show the command as the reader types it, mark each part they must replace, and say what they should see after it. Put a warning before the step it guards.
- Replace each generic claim with the fact that makes it useful (the name, the number, the command), or delete it.

## Check it against the repository

Before the document ships:

- Run each example with concrete inputs, in a scratch directory where it writes anything. For a command that deletes or overwrites existing data, publishes, deploys, spends money or needs credentials, ask the user first, or leave it unrun and say so.
- Check that paths and links resolve, and each claim about behaviour against the code or a run, not against memory or the document's previous version.
- For counts, file trees and pasted output, give the command that regenerates them, or leave them out. They go stale first.

Tell the user which commands and claims you could not check, and why.
