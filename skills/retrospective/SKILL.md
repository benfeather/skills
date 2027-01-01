---
name: retrospective
description: Reviews a finished session for what slowed agents down or needed the user's correction, and files a ranked follow-up issue for each fix. Use when asked for a retrospective, or when the user repeats a correction.
---

# Retrospective

Find what in this session cost the user attention or cost agents time, and file an issue for each fix worth making. Change nothing in the repository here: the issues are the output, and the user decides which get built.

## Find the obstacles

Work from the record, not from memory: the thread, including what was compacted where the product can read it back, delegates' reports and checkpoints, review findings and CI runs. Look for:

- **Navigation**: searching, or opening the wrong files, before finding the right one.
- **Automated checks**: a mistake the user, a reviewer or a late CI run caught that a check could have caught sooner.
- **Coding standards**: a judgement call that review overturned and that will come up again.
- **Agent instructions**: text that misled, was stale or was missing, and text nobody needed, where the fix is deleting it.
- **Tooling**: a command that was slow, flaky, absent or scripted around, and time spent waiting or polling.

Each correction the user made is an item: name its cause and the earliest step that could have caught it.

Keep an item only if you can cite its moment in the record, and group the items that share a cause. Filing nothing is a valid result.

## Choose each fix

Propose the strongest mechanism that fits, in this order: the shape of the code, so the mistake is hard to make, then a type, a lint whose error names the fix, a test, and instruction text last. Say why the stronger ones don't fit.

Reserve new instruction text that corrects behaviour for a failure that came back, so search the tracker and the history for an earlier occurrence. Agents can apply a written correction as a hard rule far beyond its case. A first occurrence still gets any stronger fix that fits, such as a changed default, a clearer error or a deterministic setup; where none fits, propose no fix and say why. A fact about the environment that defied a reasonable guess is not a correction, and can be written down the first time.

## Rank and file

Rank by what the obstacle cost and how likely it is to recur. What reached the user, such as a correction or a wrong result, ranks above what cost only agent time, and a repeat ranks above a first occurrence.

Write each issue for a reader with none of this thread: what was run, what happened and what was expected, then the fix, its mechanism and its severity. End with how the fix will be observed, as the check that fails on this session's mistake or the measure that should drop, so a later session can tell whether it helped.

Each issue belongs where its fix lands: a fault in a tool belongs on the tool's repository, not on the project that used it. Search that tracker first; a match gets a comment with what its thread lacks, in place of a new issue. The same rules cover posting an issue and posting a comment:

- **A repository the user owns**: post as the user's or the project's instructions say. Where neither names the tracker or says agents may post there, list the items in your reply and ask first.
- **Any other repository**: a post there speaks for the user in public. Load the `contribute` skill, show the user the draft, and post only after the user says yes to that post.

A tracker may be public even when the user owns it. Before anything goes to a public one, cut the report down to a reproduction that is safe to publish: no private code, paths, credentials or session details, unless the user says that detail may go.

## Reply

Give the ranked list: each item with its evidence, its mechanism, and its issue's link, a note that it waits for the user's yes, or "no fix proposed" with the reason.

End by asking which of the listed issues the user wants worked on now, and start none of them before the answer.

When a workflow run continues from here, the question doesn't hold it up: load the `verify` skill for the handoff, and put the question at its end.
