---
name: codebase-design
description: Defines deep modules, interfaces and seams, and finds and fixes design faults in existing code. Use when designing a module's interface, placing a seam, improving the architecture, making code more testable, or when code is hard to change.
---

# Codebase design

Design deep modules and test them through their interface.

## Terms

- **Module**: anything with an interface and an implementation, at any scale from a function to a slice that spans tiers.
- **Interface**: everything a caller must know to use the module correctly: the signature, and also the invariants, required call order, error modes, configuration and performance.
- **Implementation**: the code inside a module.
- **Depth** measures leverage: how much behaviour a caller gets for each thing they must learn. A **deep** module hides a lot behind a small interface. A **shallow** one has an interface nearly as complex as its implementation. Depth is judged at the interface, not by line count, so a deep module can be made of small parts inside.
- **Locality**: what depth buys maintainers. A change, a bug and its fix are in one place.
- **Seam**: a place where behaviour can change without editing the code there. An **internal seam** is private to the implementation, for the module's own tests. The **external seam** is the one callers see.
- **Adapter**: an implementation in the role of satisfying an interface at a seam, such as the production one or an in-memory stand-in.
- **Deletion test**: imagine the module deleted. If deleting it makes callers learn the decisions it hid, it earns its place. If callers would simply call what was beneath it, it was a pass-through.

## Calls that go wrong

- **Avoid ports for variation nobody asked for.** Each one costs every reader. Two adapters that exist, commonly production and a stand-in a test needs, make the seam real.
- **Split by what is hidden, not by step in time.** When several steps need the same decision, give one module ownership of it.
- **The interface is the test surface.** When a test is hard to write, exporting an internal, adding a test-only parameter or exposing state widens what every caller must learn and ties the test to the implementation. If a required observable outcome is hard to exercise, reconsider the interface or the dependency seam.
- **Replace tests, don't layer them.** When shallow modules merge into a deep one, move regression coverage to the new interface, then remove the tests it supersedes.

## Dependencies decide the seam

Prefer a controllable real dependency in tests. Otherwise:

- **In-process** (computation, in-memory state): no extra seam needed. Test through the interface directly.
- **Local-substitutable** (a database or filesystem with a local stand-in): run the stand-in in the tests. The seam is internal and the interface shows no port.
- **Remote but owned** (the project's own service across a network): ports and adapters. A port at the seam, a transport adapter in production and an in-memory adapter in tests.
- **True external** (a third party's service): an injected port, with a mock adapter in tests.

## Design it twice

When the interface is contested or the user asks for alternatives, explore substantially different interfaces under different constraints. Give parallel agents the same caller requirements, dependencies and project glossary, this skill, and a different design constraint each. Compare by depth, locality and where the seam sits, and recommend one or a hybrid. The user picks. If building the chosen design shows the sketch was wrong, redo the design instead of patching it.

## Improving existing code

When the user asks to improve a codebase's design, or work you are building meets a design fault, find candidates by evidence and name the files. The leads: one decision that takes edits in many files, callers reaching past an interface, tests that must mock internals, the same workaround at unrelated call sites, and types that need casts or other escape hatches. For the first lead, run `python3 <this skill's directory>/scripts/cochange.py` from inside the repository. Each line it prints is a count and two files that changed in the same commit that many times, and `--help` lists its options. If it prints nothing, no two files changed together more than once: use the other leads.

A lead becomes a candidate once you can name the decision that leaked. A source file and its test change together for good reason, and so do a skill and its reference file, a manifest and its lockfile, and the two sides of a conversion at a boundary.

Rank by what the deepening buys and fix the best first, without asking. Every such fix keeps observable behaviour and callers' contracts as they are. A fix goes in the task's change only when all three of these hold: the task needs it, it stays inside the implementation the task already changes, and no other caller has to migrate. A fix that misses any of the three is its own change: a branch cut from the commit the task started from, in a worktree of its own so the task's uncommitted work stays put, with tests moved to the new interface first, verified on its own and handed over with its branch and commit through the project's usual review, so the task's diff still matches what was asked.

A fix that would change behaviour the user would notice, or an interface other projects or people depend on, waits for the user's answer. A delegate fixes only the faults within its brief and reports the rest to its orchestrator.

Report each improvement made with its evidence, and each one found and left.

## The design

When asked for a design, give the user:

- the interface, including its non-type obligations
- what the module hides, and how it fares on the deletion test
- where the seam is and which adapters fill it, or that it needs none
- how its behaviour is tested through that interface, given its dependencies

A request for a design gets the design, not the build. When building, load the `coding-standards` skill, and load the `testing` skill before writing its tests.
