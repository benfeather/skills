---
name: coding-standards
description: Standards for code that no formatter, linter or type checker enforces, with GDScript, script, tool and repo-setup guidance. Use when writing, refactoring or reviewing code, adding a script or tool, or setting up a repo's checks.
---

# Coding standards

The project's own rules win where they differ from these: its `CODING_STANDARDS.md`, its instruction files and its tool config. What its formatter, linter and type checker enforce is not repeated here.

Read as well:

- [references/godot-rules.md](references/godot-rules.md) before writing or reviewing GDScript.
- [references/scripts-and-tools.md](references/scripts-and-tools.md) before adding a script, a CLI, a server or another tool.
- [references/setup.md](references/setup.md) before creating a repo or changing its gate, lint, format, typecheck or test setup, and [references/godot-setup.md](references/godot-setup.md) when that repo is a Godot project.

## Design

These use the `codebase-design` skill's terms. Load that skill when the work is to shape a module's interface or place a seam.

- Build the simplest complete version. An option, an abstraction or a general case waits for its second caller, because each one is code the next reader must rule out.
- Delete the code you replace. A compatibility shim stays only for a caller this change cannot reach, such as a published interface or saved data.
- Keep logic pure and I/O at the edge. A module takes its collaborators (clock, randomness, store, network, engine nodes) as arguments, so a test can run it offline and step time.
- A tuned value, such as a limit, a rate or a default, has one owner. Other code and tests refer to it by name, so retuning it is a one-line change.

## Limits

Size limits belong in the linter's config. Where the project's linter sets none, work to 300 lines a file (blank lines and comments aside), 60 lines a function, 4 parameters (past that, pass one object or data class), 3 levels of nesting and 10 imports or preloads a file.

A unit that reaches a limit has a second concern: split it out along a seam. Raising the threshold or compacting the code to fit leaves the problem in place.

## Suppressions

A lint, type or warning suppression is for a rule the code cannot satisfy. Where a different design would satisfy it, change the design. Each suppression names its rule and gives the reason.

## Comments

A comment states a constraint the code can't show: why a surprising choice was made, an invariant another file relies on, a race, a workaround and its cause. A doc comment is held to the same bar, so a public symbol gets one only when its callers must know something its name and signature don't say. Comments describe the code as it stands, since git holds the history.

## Tests

Load the `testing` skill before writing or changing a test. It states the bar a committed test clears: breaking the behaviour fails the test, and changing internals does not.
