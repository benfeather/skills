---
name: prototype
description: Builds a throwaway prototype that answers one design question, as a shareable HTML file for state or logic or as switchable UI variants on one route. Use when the user asks for a prototype, wants to try a state model or logic before it is built, wants to compare options for how a page looks, or when running something would settle a design fork.
---

# Prototype

A prototype settles one design question by putting something that runs in front of the user, for when reacting to it is quicker than agreeing on a description. It is thrown away: only the answer is kept.

## The question first

Before building, tell the user:

```
Question: <the one decision this prototype settles>
Settled when: <what will be seen, and by whom, that decides it>
```

Take the question from the conversation. Ask the user only when you can't tell which decision the prototype serves. A second question that turns up is a second prototype: name it and leave it out of this one.

Who observes depends on the question. How something feels, looks or sounds is the user's to judge, so put the variants in front of them without picking one. A fact, such as whether a state model allows a sequence, you can observe by running the prototype yourself, and you report it with what you saw.

## Build the least that answers it

Build only what the observation needs: no tests, no error handling beyond what makes it run, and state in memory unless persistence is the question. Stub anything that would write to real data or reach a real service.

- When the question is about state, logic or the shape of data, read [references/html-file.md](references/html-file.md) and build that.
- When the question is how a page or component should look or be laid out, read [references/ui-variants.md](references/ui-variants.md) and build that.
- When neither fits, build the smallest runnable thing in the project's own stack that shows the observation.

## Keep it from landing

Prototype code skips what production code needs, so it lives where it can't be merged by accident:

- An HTML file goes outside the repository's tracked files, in a directory the project ignores or the system's temporary directory, with `prototype` in its name.
- Anything that needs the project's source goes on a branch of its own, `prototype/<question>`, cut from the current one, and only the prototype's files are committed there. Use a separate worktree when the working tree holds uncommitted work.

The branch is not merged and no pull request is opened from it. When the question is answered, stop what you started to serve the prototype, return to the branch you came from, and leave the prototype in place as the record of what the user saw. Deleting it is the user's call. Whoever builds the chosen design writes it again to the project's standards.

## Show it and take the answer back

Run it once yourself, so the user is not handed something broken. Then give the user the question, how to open it (the file's path, or the URL for each variant) and what to watch for, and wait for their reaction.

Record the question, the user's answer in their words, and where the prototype is. An answer that mixes variants, or picks none, is still the answer. It is a decision about the design and not a go-ahead to build it.

When the `grilling` skill sent you here, the record goes back to the interview: then load the `grilling` skill. Otherwise give the record to the user and stop there.
