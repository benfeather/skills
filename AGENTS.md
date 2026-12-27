# skills

Ben's agent skills, shipped as one plugin, `benfeather-skills`, for Claude Code and Codex.
Each skill lives at `skills/<name>/SKILL.md`, and the folder name is the skill's `name`.

The tools the skills run (`godot-cli`, `blender-cli`, `skill-evals`, `skill-lint`) live in [benfeather/agent-tools](https://github.com/benfeather/agent-tools): change a tool there. A one-off script or a thin wrapper over a CLI such as `git` or `gh` belongs here, in its skill's `scripts/`.

## Agent skills

### Issue tracker

GitHub issues on `benfeather/skills`, through `gh`. See `docs/agents/issue-tracker.md`.

### Triage labels

The five default labels, each named for its role. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: `GLOSSARY.md` and `docs/adr/` at the root. See `docs/agents/domain.md`.

### Landing

A PR per ticket to `master`, from a worker's T3 Code worktree, merged when the gate is green. See `docs/agents/landing.md`.
