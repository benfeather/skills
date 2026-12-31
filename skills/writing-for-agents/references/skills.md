# Writing a skill

## Frontmatter

- `name`: up to 64 characters of lowercase letters, digits and hyphens, equal to the folder name, with no hyphen first, last or doubled. Codex shows the model only names and paths by default, so the name should say the task.
- `description`: up to 1,024 characters, or the project lint's budget where that is tighter. Say what the skill does, then "Use when" followed by the request in the user's words. Name kinds of request, not a list of synonyms. Leave the method to the body. Add an exclusion only against misrouting you have seen.
- `compatibility`: declare each hard dependency, such as a CLI or an agent product. Public tools may be named in the body.

Other fields and substitutions are product-specific. `${CLAUDE_SKILL_DIR}`, `$ARGUMENTS` and `!` command injection work only in Claude Code.

## Activation is not reliable

Codex hides descriptions from the model unless the user sets `omit_skill_descriptions = false`. Claude Code drops the descriptions of the least-used skills when the list outgrows its budget. In one set of evals, skills whose descriptions said to load them before a kind of work loaded in 0 of 9 runs that did not name them.

So a skill's body names the next skill, a brief to a subagent names the skills to load, and a rule that must fire at a moment, such as before calling work done, goes in `AGENTS.md` or a hook.

## User-only skills

Leave a skill open to the model unless only the user should start it, because it is an entry point or it authorises side effects. A user-only skill needs both controls, since Codex ignores the first:

```yaml
# SKILL.md frontmatter
disable-model-invocation: true
```

```yaml
# agents/openai.yaml
policy:
  allow_implicit_invocation: false
```

The cost: no other skill and no subagent can invoke it. Put what they need from it in a reference file and point them to that.

## Size and layout

- A rewrite accounts for the skill's whole folder: keep scripts and assets that work, and rewrite or delete each reference file.
- Keep `SKILL.md` under 500 lines and 5,000 tokens, with the most important text first. After a compaction Claude Code restores only the first 5,000 tokens of a skill.
- Move what only some tasks need into `references/`. Link each file from `SKILL.md` itself, by a path relative to the skill's folder, in a sentence that says when to read it. A file reached through another reference may be read only in part.
- Refer to another skill by name, not by a link into its files.
- Put deterministic or repeated work in `scripts/`. Say whether to run a script or read it. A script takes no interactive input, answers `--help`, and fails with an error that says what to do.

## Test a description

1. Write about 20 realistic requests. Half should load the skill, in varied wording, some without naming its subject. Half are near misses that share its words and need something else. Make them hard enough that an agent would want help, since agents skip skills for trivial work.
2. Run each about three times with descriptions visible to the model. A request that should load the skill passes when it does in more than half its runs, and a near miss passes when it does in fewer than half.
3. Hold some requests back. Revise from the failures in the rest by naming the kind of request, not by adding the failed request's keywords, then check the held-back set.

Lint the finished skill with `skill-lint` where the project has it.
