---
name: prototype
description: Builds a throwaway prototype to answer one design question. Use when the user asks for a prototype, wants to try a state model or logic before building it, wants to compare looks for a page, or when running something would settle a fork.
---

# Prototype

## The question first

Before building, tell the user:

```
Question: <the one decision this prototype settles>
Settled when: <what will be seen, and by whom, that decides it>
```

Take the question from the conversation. Ask the user only when you can't tell which decision the prototype serves. A second question that turns up is a second prototype: name it and leave it out of this one.

Run and report anything the stated observation can decide. Leave preferences to the user without picking a winner.

## Build the least that answers it

Build only what the observation needs: no tests, no error handling beyond what makes it run, and state in memory. When persistence is the question, use disposable storage. Stub anything that would write to real data or reach a real service.

- When the question is about state, logic or the shape of data, read [references/html-file.md](references/html-file.md) and build that.
- When the question is how a page or component should look or be laid out, read [references/ui-variants.md](references/ui-variants.md) and build that.
- When the observation depends on the project's runtime, or neither form fits, use the smallest runnable example in that stack instead.

## Keep it from landing

Prototype code skips what production code needs, so it lives where it can't be merged by accident:

- Anything self-contained goes outside the repository, in the system's temporary directory or a folder the user names, with `prototype` in its name. A build or a deploy can copy an ignored file that sits inside it.
- Anything else goes in a separate worktree on a branch of its own, `prototype/<question>`, made before the first edit and cut from the current branch.

The branch is not merged and no pull request is opened from it. When the run ends, stop what you started to serve the prototype and leave the prototype in place as the record of what was seen. Deleting it is the user's call. Whoever builds the chosen design writes it again to the project's standards.

## Take the answer back

Run the prototype yourself first, so the user is not handed something broken. For a fact, record what you ran and observed. For a judgement, show the user how to try it (the file's path, or the URL for each variant, and what to watch for) and record their answer in their words. An answer that mixes variants, or picks none, is still the answer. If the premise fails or the evidence is inconclusive, record what failed and what remains open.

The result names the question and where the prototype is. Record a design decision only when the evidence or the user's answer settles it, and neither is a go-ahead to build.

When an `interview` session sent the fork here, resume it with the result against the original question, keeping the interview's caller. When the workflow continues and no interview is under way, then load the `interview` skill with the result. For a standalone request, give the user the result and stop.
