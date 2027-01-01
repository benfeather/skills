---
name: godot
description: 'Runs Godot 4 through `godot-cli` on a machine shared with other agents, and lists confirmed engine traps. Use when editing, running, testing, capturing, importing or exporting a Godot project (a `project.godot`, `.gd` or `.tscn` file).'
compatibility: Needs the `@benfeather/godot-cli` package in the project.
---

# Godot

Read the project's `AGENTS.md` first: its rules win over this skill, including its rules on who judges the look and when to make captures. Where it names its own CLI, gate or test runner, use that.

Before changing engine code, scenes, resources or settings, read the areas your change touches in [references/traps.md](references/traps.md). For GDScript style, load the `coding-standards` skill.

## Running the engine

- **Run every Godot process through `godot-cli`**, as `bunx --no-install godot-cli <command>` from the project. A project without it runs `bun add -d @benfeather/godot-cli` first: the npm package named plain `godot-cli` is an unrelated tool, and `bunx` can run a cached copy of it even with `--no-install`. The right one opens its help with "Godot repository operations".
- **The help is the documentation.** `godot-cli help` lists the commands and each one's `--help` explains it. Reach for a command before writing a script, and when one falls short, say what it lacked in your report.
- **Code that runs inside Godot is GDScript**, a one-off probe included. The rules for scripts and tools cover only code outside the engine.

## Sharing the machine

Every run holds leases from pools that all agents on the machine share, with `blender-cli` too: an engine slot, a claim on the engine memory and, for a drawn run, the GPU. A run queues until they are free, so a wait is normal: `godot-cli doctor` shows who holds what. Keep the queue moving:

- **Draw only for a picture or a frame time.** Logic, physics and parse checks run headless.
- **Take every shot, angle and variant in one run** that quits as soon as it has them.
- **Pass `--timed` only when the result is a frame time**, as it takes the whole card.
- **In each round of work, play only the scenarios the change reaches** (`--since <base>`). The full drawn set runs once, at landing.
- **Close an editor started with `--render gpu` as soon as its work is done**: every timed run on the machine is refused until then.
- **Leave `ENGINE_RUNTIME_GPU_SLOTS` unset.** A lower value holds up every run behind yours.

Start a drawn run, or one that may outlast the shell's time limit, as a job: `godot-cli job start "<operation>" -- <its arguments>` keeps its place in the queue however long it waits, then `godot-cli job wait <id>` blocks until it settles. The wait gives up after 540 s, so set the shell's timeout above that and wait again.

Draw on the display `godot-cli` starts, never on a session you build by hand. A session bus started in a temporary `XDG_RUNTIME_DIR` mounts the user's shared files, writable, at `$dir/doc`, and an `rm -rf` of that folder deletes them.

## The editor

The editor runs the `godot_mcp_toolkit` add-on. An editor open on this checkout owns its scenes, resources and `project.godot`, so change those through the toolkit: a text edit beside it can be overwritten by its next save. From a worktree use `godot-cli mcp call`, because native Godot MCP tools reach only the main checkout's editor. Each checkout has one editor and one agent session. With no editor open, edit a value or a path as text, and start an editor to add or move nodes: a scene saved by a headless run loses its UIDs.

## Reading results

- Read [references/captures.md](references/captures.md) when `scene walk` flags frames: what each flag finds, misses and raises falsely.
- Read [references/placement.md](references/placement.md) before fixing a `scene placement-audit` finding or adding a `placement:*` group.

## Adding a trap

When you confirm engine behaviour that surprised you and that any project could hit, add it to [references/traps.md](references/traps.md) under its area, marked with the version you saw it on.
