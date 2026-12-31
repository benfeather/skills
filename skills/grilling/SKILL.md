---
name: grilling
description: Interviews the user about a plan, design or decision in rounds of numbered questions until every open decision is settled. Use when the user asks to be grilled, wants a plan stress-tested, or brings an idea that is not yet settled.
---

# Grilling

Get what the user knows and wants into a record a spec can be written from. Their thoughts may arrive scattered and leave out what matters, such as how a result is verified. Raise that yourself, so the outcome does not depend on what they remember to say.

## Rounds

A round asks every decision that does not hang on an answer you lack, then waits. One question at a time makes the user the bottleneck.

Give each question a number that stays unique for the whole interview, and a recommended answer worded so "yes" accepts it:

```
**4. <title>** <the question, with its options>
Recommend: <your answer and its reason>
```

Write the round as an ordinary message: a question tool caps the questions and narrows the answers to its options. The next round carries each question the user skipped, and each answer that conflicts with an earlier one or with a fact you found.

When the user changes topic, follow at once. Name what was left unfinished in one line, such as "Parked: 4, where sessions are stored", and bring it back in a later round.

## Facts and forks

Ask the user only for decisions. Look facts up yourself, with a subagent for a large search, and hold back a question that a search still running might answer.

When running something would settle a fork, load the `prototype` skill and bring the result back.

## Ending

The interview is done when every fact is looked up and no decision is open except those the user deferred. Put the record to the user, worded so "yes" confirms it:

- **Destination**: what is true when the work is done, in a sentence or two.
- **Claims**: each a sentence the user would recognise, with how it will be observed.
- **Fog**: each question raised and not settled, parked threads included.

Start no implementation before that yes. After it, give the record to the skill that called this one, or with no caller, then load the `to-spec` skill.
