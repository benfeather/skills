# GDScript

Godot 4, statically typed. The formatter, gdlint and the untyped-declaration error enforce the style guide's mechanics, so the rules here are the ones those checks miss. Load the `godot` skill for architecture, lifetimes, engine traps and how to run tests.

## Typing

- Write `:=` only where the right-hand side states the type (`Vector3.ZERO`, `Foo.new()`). Otherwise annotate.
- Type collections: `Array[Enemy]`, `Dictionary[StringName, int]`.
- Give anything that returns `Variant` an explicit type: `var count: int = counts.get(key, 0)`. Use the typed math helpers (`absf`, `clampi`, `maxf`, `mini`) over `abs`, `clamp`, `max` and `min`.
- Ids and dictionary keys are `StringName` (`&"jump"`).
- Cast with `as` only where the type is guaranteed. Otherwise branch with `if node is Enemy:`.

## Naming and layout

- A reusable script has a `class_name`, and its file is that name in snake_case. A script used only by its own scene may stay unnamed.
- Signals are past tense (`died`, `health_changed`). Handlers are `_on_<node>_<signal>`.
- Booleans start with `is_`, `can_` or `has_`. Enum types are singular, with unprefixed members.
- Write `and`, `or` and `not`, not `&&`, `||` and `!`.
- A variable used by one method is a local.
- gdlint orders the members above the methods. Order the methods yourself: static methods, built-in virtuals (`_init`, `_ready`, `_process`, …), overrides, public methods, private methods, then inner classes.
- A class that other scripts use lives in its own file, not as an inner class.

## Limits

gdlint checks file length, parameters and public methods. It has no check for function length, nesting depth or preloads per file, so hold those three to the skill's Limits section by hand.

## Comments

A `##` comment is what the editor shows as documentation. Put there what a class requires of its users and the code can't show: what a subclass sets and overrides, and what its scene must provide.

## Tests (GUT)

- Tests mirror the source path: `res://player/movement.gd` is tested by `res://tests/player/movement_test.gd`. The script extends `GutTest`, with one `test_<what_holds>` per behaviour, named as a sentence.
- In scope: the `RefCounted` brains and core systems (saves, networking, game state, rules), tested through their public interface. Out of scope: scene wiring, game feel and visuals, which are judged by running the game.
- A seam's fake is a real stand-in where the engine has one (`OfflineMultiplayerPeer`, a seeded `RandomNumberGenerator`, a stepped clock). Use a GUT double only at an engine or external boundary that has none.
