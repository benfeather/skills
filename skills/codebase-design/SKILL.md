---
name: codebase-design
description: Defines deep and shallow modules, interfaces, seams and adapters, and the calls that decide a module's design. Use when designing or reshaping a module's interface, placing a seam, making code easier to test, or when another skill uses these terms.
---

# Codebase design

Design deep modules: a lot of behaviour behind a small interface, tested through that interface.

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

- **A seam with one adapter is hypothetical.** A port introduced for variation nobody asked for costs every reader. Two adapters that exist, commonly production and a stand-in a test needs, make the seam real.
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

When the interface is contested or the user asks for alternatives, explore substantially different interfaces under different constraints. Give parallel agents the same caller requirements, dependencies and project glossary, this skill, and a different design constraint each. Compare by depth, locality and where the seam sits, and recommend one or a hybrid. The user picks.

## The design

When asked for a design, give the user:

- the interface, including its non-type obligations
- what the module hides, and how it fares on the deletion test
- where the seam is and which adapters fill it, or that it needs none
- how its behaviour is tested through that interface, given its dependencies

A request to design is not a request to build. When the user asks for the build, load the `coding-standards` skill, and load the `testing` skill before writing its tests.
