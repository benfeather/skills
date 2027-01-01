# Working on courier

Work is tracked as GitHub issues, read and written with `gh issue`. Nothing about planned work is kept in the repo.

- A feature has one issue, and that issue is its spec. Whoever builds the feature has read the issue and the repo, and nothing else.
- A spec that adds or changes settings gives them in one `toml` code block, each under its table with its default, as `settings.toml` will have them. A setting whose default isn't decided is left out of the block.
- A spec that can be built as it stands has the label `ready-for-agent`. One that waits on somebody's answer has `needs-info` instead.
