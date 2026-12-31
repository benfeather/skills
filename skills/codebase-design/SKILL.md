---
name: codebase-design
description: Defines deep and shallow modules, interfaces, seams and adapters, and the calls that decide a module's design. Use when designing or reshaping a module's interface, placing a seam, making code easier to test, or when another skill uses these terms.
---

# Codebase design

Design deep modules: a lot of behaviour behind a small interface, tested through that interface.

## Terms

Other skills use these words with these meanings.

- **Module**: anything with an interface and an implementation, at any scale from a function to a slice that spans tiers.
- **Interface**: everything a caller must know to use the module correctly: the signature, and also the invariants, required call order, error modes, configuration and performance.
- **Depth**: how much behaviour a caller gets for each thing they must learn. A **deep** module hides a lot behind a small interface. A **shallow** one has an interface nearly as complex as its implementation. Depth is judged at the interface, not by line count, so a deep module can be made of small parts inside.
- **Locality** and **leverage**: what depth buys. Maintainers find a change, a bug and its fix in one place. Callers get more behaviour for each thing they learn.
- **Seam**: where a module's interface sits, and so where behaviour can be swapped without editing the code on either side. Placing it is a separate decision from what goes behind it. An **internal seam** is private to the implementation, for the module's own tests. The **external seam** is the one callers see.
- **Adapter**: a concrete thing that fills a seam, such as the production implementation or an in-memory stand-in.
- **Deletion test**: imagine the module deleted. If its complexity reappears in several callers, it earns its place. If callers would simply call what was beneath it, it was a pass-through.

## Calls that go wrong

- **A layer for one caller.** A wrapper that only forwards calls fails the deletion test: put the code where it is used.
- **A seam with one adapter is hypothetical.** An interface, a strategy, an option or a config flag added for variation nobody asked for costs every reader. Two adapters that exist, commonly production and a stand-in a test needs, make the seam real.
- **Split by what is hidden, not by step in time.** Modules cut along the order of operations each end up knowing the same decision, so one change to it edits them all. Give each decision that could change to one module, and let the steps be its implementation.
- **The interface is the test surface.** When a test is hard to write, exporting an internal, adding a test-only parameter or exposing state widens what every caller must learn and ties the test to the implementation. If the behaviour cannot be reached through the interface, the module is the wrong shape: the hard part wants its own interface, or a dependency wants a seam.
- **Replace tests, don't layer them.** When shallow modules merge into a deep one, tests at the new interface take the place of the old modules' tests.

## Dependencies decide the seam

Classify what the module depends on:

- **In-process** (computation, in-memory state): no seam. Test through the interface directly.
- **Local-substitutable** (a database or filesystem with a local stand-in): run the stand-in in the tests. The seam is internal and the interface shows no port.
- **Remote but owned** (the project's own service across a network): ports and adapters. A port at the seam, a transport adapter in production and an in-memory adapter in tests.
- **True external** (a third party's service): an injected port, with a mock adapter in tests.

## Design it twice

When the interface is contested or the user asks for alternatives, produce at least three designs that differ in kind, each under its own constraint: the smallest interface, the most common caller's case made trivial, the most flexibility, or ports and adapters. Where subagents are available, give each constraint to a separate agent in a fresh context, since designs written in one context converge, and name this skill in each brief. Compare by depth, locality and where the seam sits, and recommend one or a hybrid. The user picks.

## A design is done when it states

- the interface: the signature, and each invariant, ordering rule and error a caller must know
- what the module hides, and how it fares on the deletion test
- where the seam is and which adapters fill it, or that it needs none
- how its behaviour is tested through that interface, given its dependencies

Give that to the user. A request to design is not a request to build. When the user asks for the build, load the `coding-standards` skill, and load the `testing` skill before writing its tests.
