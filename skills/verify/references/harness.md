# A project's verification harness

A harness is a project's scripted way to drive its real app as a user does and keep the evidence. Every later proof reuses it, and its reader is an agent that has never seen the app.

Build one, or bring one back in line, only when the user asks. To verify a change without that request, drive the path it affects and repair only the recipe that path needs.

It lives in the project:

- `docs/agents/verify.md`, written from [assets/harness.md](../assets/harness.md).
- `docs/agents/verify/<feature>.md`, one recipe per feature, written from [assets/feature.md](../assets/feature.md).
- `scripts/verify/`, the helpers both call. Prefer a helper with `--help` and errors that say what to do over prose that explains a sequence.
- A line in the project's `AGENTS.md` that says what the harness drives and points to `docs/agents/verify.md`.

## Build it

Fill every section of the templates from the repo: its own start command, ports, seed data and auth, and the way it can already be driven, such as end-to-end specs, a debug port, an endpoint or the engine's runner (`godot-cli`, `blender-cli`). Ask the user only what the repo cannot tell you. When the checkout does not build or start, fix that first or report it: a harness written against a broken base teaches wrong steps.

- Launch reaches a usable state, which is stricter than a process that answers: a database's health check can pass while its init scripts still run.
- When two instances cannot run side by side, the harness says so and refuses to drive an instance it did not start.
- Drive through stable handles (ARIA names, data attributes, prompts, routes, node paths) and the real user path, not an internal setter or a test-only endpoint.
- Evidence captures the action and the resulting state, with side effects such as files, rows and messages beside what is visible. A dry run proves only what you watch it skip.
- Cleanup stops what the run started, by recorded process or session and not by process name. It removes scratch state and leaves the evidence at the path the harness names.

Seed three to five recipes for features a user can reach.

The harness is done when you have followed it once end to end (launch, doctor, one recipe, cleanup) and the evidence is still at its path. If you proved it in a stand-in for the real target, such as a container for a fresh machine, list each setup step the stand-in did that the target will not. Those stay unverified.

## Keep it current

A recipe goes stale when the app changes. To bring the harness back in line, read each recipe against the source and then drive every feature live, even where the source looks unchanged. Run doctor before the first drive and after each failed one.

Edit only the harness files. A recipe that no longer matches the app is drift, which you fix in the recipe, or a product bug, which you report to the user and leave out of the commit. Working behaviour the harness cannot drive is a gap in the harness: fix it there. Drive each fix again before you commit it.

End with one outcome and say which: clean, changed (one commit of proven fixes), or blocked with what stopped it. A feature counts as unreachable only with the missing prerequisite and the route you tried named.
