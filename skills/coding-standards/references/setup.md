# Repo setup

The target for a new repo's checks, and for a change the user asked for to an existing repo's. Each value is a starting point that the project tunes in its own config.

## The gate

- One gate command runs every check in order (format, lint, typecheck, test, dead code), stops at the first failure and exits non-zero. A pre-commit hook runs its fast part.
- The gate's test step runs only the tests the change affects. The full suite runs in CI or before a merge. Test runs use every core, and the runner reports slow tests and fails any test over a time budget.
- Check output is short and structured, so an agent reads a failure without scrolling a log.

## Rules live in config

A rule a tool can check goes in that tool's config, with an error that names the fix. `CODING_STANDARDS.md` holds only the project's judgement calls that no tool checks, and opens with this line:

```
Baseline: the `coding-standards` skill. These rules are this project's own, and win where they differ.
```

Set the size limits from the skill's Limits section in the linter. In oxlint they are `eslint/max-lines` and `eslint/max-lines-per-function` (both with `skipBlankLines` and `skipComments`), `eslint/max-params`, `eslint/max-depth`, `eslint/max-nested-callbacks` and `import/max-dependencies`.

## Suppressions

A suppression that is unused, or lacks its rule or its reason, fails the gate. The reason follows `--`:

```ts
// oxlint-disable-next-line eslint/no-console -- the CLI's output
```

For TypeScript or JavaScript with oxlint and fallow, turn on:

- oxlint's `reportUnusedDisableDirectives` option and `unicorn/no-abusive-eslint-disable`.
- `typescript/ban-ts-comment`, allowing `@ts-expect-error` with a description and banning `@ts-ignore` and `@ts-nocheck`.
- `require-description` from `@eslint-community/eslint-plugin-eslint-comments`. Load the plugin through `jsPlugins` as `{ "name": "eslint-comments", "specifier": "@eslint-community/eslint-plugin-eslint-comments" }`, and list `oxlint-disable`, `oxlint-disable-line`, `oxlint-disable-next-line` and `oxlint-enable` in the rule's `additionalDirectives`.
- fallow's `stale-suppressions` and `require-suppression-reason`.
