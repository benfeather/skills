# Agent Skills

Ben’s custom agent skills ship as one plugin, `benfeather-skills`, for Claude Code and Codex.
Each skill lives at `skills/<name>/SKILL.md`. The folder name must match the skill’s `name`.

## Workflow

[Start](skills/start/SKILL.md) defines where to enter the workflow. A change Ben can state in one sentence can go straight to implementation and verification.

1. **Start** with a rough outline of the idea or feature. Invoke `start` to identify the next step.
2. **Grill** with `grilling` until Ben and the agent agree on the design.
3. **Prototype** with `prototype` when trying alternatives can settle a design question. Bring the result back to the interview.
4. **Write the spec** with `to-spec`. Publish the decisions and identify any open questions.
5. **Create tickets** with `to-tickets`. Record which tickets block others.
6. **Implement** a single ticket in this thread if it fits in context. Use `orchestrator` for parallel tickets or larger work. Each worker must verify its ticket before handing it back for review.
7. **Audit comments** with `no-comments`. Trim comments in the diff to what future readers need.
8. **Review** the diff in a fresh context with `code-review`. Check it against the spec, tickets and coding standards.
9. **Run a retrospective** on the thread with `retrospective`. File follow-up issues for obstacles that slowed agents down.
10. **Hand off** with `verify`. Show Ben the evidence for each claim and how to test the result.

## Skill references

| Skill                                                                            | When to use it                                                                                                                                                      |
| -------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [`asset-pipeline`](skills/asset-pipeline/SKILL.md)                               | Take a new 3D game asset from concept art and turnaround views through modelling, rigging and in-game validation.                                                   |
| [`blender`](skills/blender/SKILL.md)                                             | Create or refine game assets in Blender, including meshes, UVs, rigs, animations and engine exports.                                                                |
| [`code-review`](skills/code-review/SKILL.md)                                     | Review the diff from a fixed baseline on two axes. Check repository standards and Fowler’s code smells, then check whether the change fulfils the issue or spec.    |
| [`codebase-design`](skills/codebase-design/SKILL.md)                             | Design deep modules that hide substantial behaviour behind a small, testable interface at a clean boundary.                                                         |
| [`coding-standards`](skills/coding-standards/SKILL.md)                           | Apply general coding practices and load language-specific guidance on demand.                                                                                       |
| [`contribute`](skills/contribute/SKILL.md)                                       | Report bugs in third-party dependencies and contribute upstream fixes that respect maintainers’ time.                                                               |
| [`diagnosing-bugs`](skills/diagnosing-bugs/SKILL.md)                             | Reproduce a bug or performance regression with a failing check. Minimise the case, form a hypothesis, instrument the code, fix the cause and add a regression test. |
| [`domain-modeling`](skills/domain-modeling/SKILL.md)                             | Test domain terms against the glossary and edge cases. Update `GLOSSARY.md` and architecture decision records (ADRs) as decisions emerge.                           |
| [`game-dev`](skills/game-dev/SKILL.md)                                           | Design and evaluate game systems, levels, game feel and accessibility across engines.                                                                               |
| [`godot`](skills/godot/SKILL.md)                                                 | Load before working in a Godot 4 project to edit GDScript, scenes and resources, run the game or export builds.                                                     |
| [`grilling`](skills/grilling/SKILL.md)                                           | Interview Ben about a plan or design until every branch of the decision tree is resolved.                                                                           |
| [`image`](skills/image/SKILL.md)                                                 | Generate or edit images, icons, illustrations, textures and mockups with Codex’s image model.                                                                       |
| [`improve-codebase-architecture`](skills/improve-codebase-architecture/SKILL.md) | Find modules worth deepening, present the options in an HTML report and work through Ben’s choice with him.                                                         |
| [`no-comments`](skills/no-comments/SKILL.md)                                     | Scan a completed ticket’s diff and remove redundant, stale or misleading comments.                                                                                  |
| [`no-prose`](skills/no-prose/SKILL.md)                                           | Replace enforceable agent instructions with code, types, lints or tests. Use blinded comparisons to test which remaining passages can be removed.                   |
| [`orchestrator`](skills/orchestrator/SKILL.md)                                   | Assign tickets to subagents, define each worker’s responsibilities and land the work through pull requests.                                                         |
| [`prototype`](skills/prototype/SKILL.md)                                         | Answer a design question with a throwaway prototype. Use a shareable HTML file for state or logic, or switch between distinct UI variants on one route.             |
| [`retrospective`](skills/retrospective/SKILL.md)                                 | After a session, rank improvements to navigation, automated checks, coding standards, agent instructions and tooling by severity.                                   |
| [`start`](skills/start/SKILL.md)                                                 | Find the right entry point in the [workflow](#workflow).                                                                                                            |
| [`testing`](skills/testing/SKILL.md)                                             | Write tests that catch real failures and keep CI fast.                                                                                                              |
| [`to-spec`](skills/to-spec/SKILL.md)                                             | Turn the existing conversation into a spec and publish it to the issue tracker without another interview.                                                           |
| [`to-tickets`](skills/to-tickets/SKILL.md)                                       | Split the agreed design into tracked tickets with explicit blockers.                                                                                                |
| [`verify`](skills/verify/SKILL.md)                                               | Demonstrate that each claim about the finished work holds with repeatable checks.                                                                                   |
| [`wrap-up`](skills/wrap-up/SKILL.md)                                             | Pause an orchestrated run at a session or usage limit and checkpoint each worker’s progress so the run can resume.                                                  |
| [`writing-for-agents`](skills/writing-for-agents/SKILL.md)                       | Write skills, `AGENTS.md`, `CLAUDE.md`, documents agents reach through those files, and prompts and briefs for other agents.                                        |
| [`writing-for-humans`](skills/writing-for-humans/SKILL.md)                       | Write READMEs, ADRs and other documents people consult to answer a question.                                                                                        |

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
- **[Domain docs](docs/agents/domain.md)** — This repository has one domain context. Keep `GLOSSARY.md` and `docs/adr/` at the root.
- **[Landing](docs/agents/landing.md)** — Open one PR per ticket from a worker’s T3 Code worktree to `master`. Merge when the gate is green.
- **[Model preferences](docs/agents/models.md)** — Pick the model and effort for a task. The user’s stated choice wins.
