# Godot repo setup

The default toolchain for a new Godot repo, and the target when the user asks to change an existing one's tooling. Each value is a starting point that the project tunes in its own config. Load the `godot` skill for how to run `godot-cli`.

**Engine**: the current stable Godot 4, pinned in `project.godot`. Add-ons are vendored, pinned and trimmed to what is used.

**Warnings**: `debug/gdscript/warnings/untyped_declaration` set to Error in `project.godot`. The gate is `godot-cli check types`, or the project's own wrapper around the same check.

**Formatter**: GDQuest's `gdscript-formatter`, set as `format.gdscript` in `godot-cli.json` (godot-cli defaults to `gdformat`) and configured in `.editorconfig`:

```ini
[*.gd]
indent_style = tab
indent_size = 4
max_line_length = 100
gdscript_formatter_quote_style = double

[addons/**]
gdscript_formatter_exclude = true
```

**Linter**: `gdlint` from gdtoolkit, with only the deviations from its defaults in `gdlintrc`:

- `function-name` and `function-variable-name`: `_?[a-z][a-z0-9]*(_[a-z0-9]+)*`
- `tab-characters: 4`
- `max-line-length: 101`. The formatter can write one column past 100, and it joins a wrapped signature of 5 or fewer parameters past the limit. Shorten that signature; don't raise the limit.
- `max-file-lines: 300`, `function-arguments-number: 4`, `max-public-methods: 20`
- `excluded_directories` covering `.godot` and `addons`

**Tests**: GUT vendored in `addons/gut`, at the release matching the engine, with tests in `tests/` mirroring the source tree, run by `godot-cli test`.

**Editor bridge**: godot_mcp_toolkit vendored in `addons/godot_mcp_toolkit` and enabled in `project.godot`. Commit the `.mcp.json` its dock writes at the root, with its bridge version pinned to the add-on's. Agents drive the editor through it, as the `godot` skill's editing doc describes.

**Git**: commit `.uid` sidecars and ignore `.godot/`.
