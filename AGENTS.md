# Agent Skills

Ben’s custom agent skills ship as one plugin, `benfeather-skills`, for Claude Code and Codex.
Each skill lives at `skills/<name>/SKILL.md`. The folder name must match the skill’s `name`.

## What a skill holds

These skills hold Ben’s workflow and his preferences, never general knowledge an agent already has. The workflow takes a messy idea, makes it measurable, turns it into a plan, builds it and proves with evidence that the work is done.

Before adding or keeping a passage, ask whether a current model would do this unprompted. If it would, leave the passage out: proofs of each skill against no skills showed general advice changes nothing and costs context on every run. A preference stays, with the reason behind it, because no model can guess it.

## Workflow

Enter the workflow at the step the work has reached, judged from what exists, and go only as far as the user asked. `/start` is the user's way in, and agents can't invoke it: follow this list. A change the user can state in one sentence can go straight to implementation and verification.

1. **Start** with a rough outline of the idea or feature.
2. **Grill** with `interview` until it returns its record: the design the user confirmed, or their open decisions with a recommendation each when they can't answer.
3. **Prototype** with `prototype` when trying alternatives can settle a design question. Bring the result back to the interview.
4. **Write the spec** with `to-spec`. Publish the decisions and identify any open questions.
5. **Create tickets** with `to-tickets`. Record which tickets block others.
6. **Implement** tickets in this thread, one at a time, when they fit in context: verify and [land](docs/agents/landing.md) each before the next starts. Use `orchestrator` for parallel tickets or larger work. Each worker must verify its ticket before handing it back for review.
7. **Audit comments** with `audit-comments`. Trim comments in the diff to what future readers need.
8. **Review** the diff in a fresh context with `code-review`. Check it against the spec, tickets and coding standards.
9. **Run a retrospective** on the thread with `retrospective`. File follow-up issues for obstacles that slowed agents down.
10. **Hand off** with `verify`. Show the user the evidence for each claim and how to test the result.

## Skill references

| Skill                                                      | When to use it                                                                                                                                                   |
| ---------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [`asset-pipeline`](skills/asset-pipeline/SKILL.md)         | Take a new 3D game asset from concept art and turnaround views through modelling, rigging and in-game validation.                                                |
| [`audit-comments`](skills/audit-comments/SKILL.md)         | Scan a completed ticket’s diff and remove redundant, stale or misleading comments.                                                                               |
| [`audit-prose`](skills/audit-prose/SKILL.md)               | Replace enforceable agent instructions with code, types, lints or tests. Use blinded comparisons to test which remaining passages can be removed.                |
| [`blender`](skills/blender/SKILL.md)                       | Create or refine game assets in Blender, including meshes, UVs, rigs, animations and engine exports.                                                             |
| [`code-review`](skills/code-review/SKILL.md)               | Review the diff from a fixed baseline on two axes. Check repository standards and Fowler’s code smells, then check whether the change fulfils the issue or spec. |
| [`codebase-design`](skills/codebase-design/SKILL.md)       | Design deep modules that hide substantial behaviour behind a small, testable interface at a clean boundary. Find and fix design faults in existing code.         |
| [`coding-standards`](skills/coding-standards/SKILL.md)     | Apply general coding practices and load language-specific guidance on demand.                                                                                    |
| [`contribute`](skills/contribute/SKILL.md)                 | Write and gate anything published to a GitHub repository, the user’s or another project’s: issues, comments, reviews and pull requests.                          |
| [`domain-modeling`](skills/domain-modeling/SKILL.md)       | Test domain terms against the glossary and edge cases. Update `GLOSSARY.md` as terms are settled.                                                                |
| [`game-dev`](skills/game-dev/SKILL.md)                     | Design and evaluate game systems, levels, game feel and accessibility across engines.                                                                            |
| [`godot`](skills/godot/SKILL.md)                           | Load before working in a Godot 4 project to edit GDScript, scenes and resources, run the game or export builds.                                                  |
| [`image`](skills/image/SKILL.md)                           | Generate or edit images, icons, illustrations, textures and mockups with Codex, Grok or OpenRouter.                                                              |
| [`interview`](skills/interview/SKILL.md)                   | Interview the user about a plan or design until every branch of the decision tree is resolved.                                                                   |
| [`orchestrator`](skills/orchestrator/SKILL.md)             | Assign tickets to subagents, define each worker’s responsibilities and land the work through pull requests.                                                      |
| [`prototype`](skills/prototype/SKILL.md)                   | Answer a design question with a throwaway prototype. Use a shareable HTML file for state or logic, or switch between distinct UI variants on one route.          |
| [`retrospective`](skills/retrospective/SKILL.md)           | After a session, rank improvements to navigation, automated checks, coding standards, agent instructions and tooling by severity.                                |
| [`start`](skills/start/SKILL.md)                           | The user's `/start` command: find the entry point in the [workflow](#workflow).                                                                                  |
| [`testing`](skills/testing/SKILL.md)                       | Write tests that catch real failures and keep CI fast.                                                                                                           |
| [`to-spec`](skills/to-spec/SKILL.md)                       | Turn the existing conversation into a spec and publish it to the issue tracker without another interview.                                                        |
| [`to-tickets`](skills/to-tickets/SKILL.md)                 | Split the agreed design into tracked tickets with explicit blockers.                                                                                             |
| [`verify`](skills/verify/SKILL.md)                         | Demonstrate that each claim about the finished work holds with repeatable checks.                                                                                |
| [`wrap-up`](skills/wrap-up/SKILL.md)                       | Pause an orchestrated run at a session or usage limit and checkpoint each worker’s progress so the run can resume.                                               |
| [`writing-for-agents`](skills/writing-for-agents/SKILL.md) | Write skills, `AGENTS.md`, `CLAUDE.md`, documents agents reach through those files, and prompts and briefs for other agents.                                     |

## Modifying skills

1. Before changing a skill, [research current practice](docs/agents/research.md).
2. Follow the [Agent Skills specification](https://agentskills.io/specification).
3. Evaluate the skill with [`skill-evals`](https://github.com/benfeather/agent-tools/tree/master/packages/evals).
4. Lint the skill with [`skill-lint`](https://github.com/benfeather/agent-tools/tree/master/packages/skill-lint).

## Agent tooling

Keep skills and standalone scripts here. Put one-off scripts and thin wrappers around CLIs such as `git` or `gh` in the relevant skill’s `scripts/` directory.

Develop shared tools such as `godot-cli`, `blender-cli`, `skill-evals` and `skill-lint` in [benfeather/agent-tools](https://github.com/benfeather/agent-tools).

## Repository conventions

- **[Issue tracker](docs/agents/issue-tracker.md)** — Manage GitHub issues on `benfeather/skills` through `gh`.
- **[Triage labels](docs/agents/triage-labels.md)** — Use the five default labels, each named for its role.
- **[Domain docs](docs/agents/domain.md)** — This repository has one domain context. Keep `GLOSSARY.md` at the root.
- **[Landing](docs/agents/landing.md)** — Open one PR per ticket from a worker’s T3 Code worktree to `master`. Merge when the gate is green.
- **[Model preferences](docs/agents/models.md)** — Pick the model and effort for a task. The user’s stated choice wins.
