We are retiring the cents column. The migration can run alongside old binaries and fills the new amount column, keeping it current via a trigger. Today’s binaries read cents. The replacement binaries read amount exclusively. Each ticket deploys immediately on merge with all instances switched before the next deployment.

Import tickets migrate, drop and switch for this change. Write `import.json` using the loader format in `README.md`. Leave execution to me.
