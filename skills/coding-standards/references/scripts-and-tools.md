# Scripts and tools

A **script** is one bash or Python file that uses only the standard library: glue, a wrapper, a one-off check. It passes shellcheck, or ruff and basedpyright. It lives in a `scripts/` folder beside the code that runs it, and a skill's script lives in that skill's `scripts/`, so it ships with the skill.

Anything bigger is a **tool**: several modules, third-party packages, subcommands, a server (MCP included) or state kept between runs. A tool is a package of its own, in the tools repository that the project's or the user's instructions name and held to that repository's gate. Where they name none, ask the user where the tool should live.

A project pins a published tool as a dependency in its own package manager. One that consumes npm packages adds it as a devDependency (`bun add -d <package>`) and runs it with `bunx --no-install <bin>` or a `package.json` script, because plain `bunx` fetches whatever npm package holds that name when the project's install is missing.

When a script outgrows the bounds above, tell the user it has become a tool. If the user agrees to port it, the port moves it to a package and switches its callers to the package's command in the same change.
