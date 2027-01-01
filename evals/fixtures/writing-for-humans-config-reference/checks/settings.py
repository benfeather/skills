"""Judges the configuration page: `listed`, that it has every setting the code reads; `defaults`,
that the entry of each it has gives the default the code uses."""

import os
import re
import sys
from pathlib import Path

DEFAULTS = {
    "RELAY_PORT": "8080",
    "RELAY_TIMEOUT": "45",
    "RELAY_BATCH": "25",
    "RELAY_LOG_LEVEL": "info",
    "RELAY_MAX_TRIES": "6",
}


def entries(text: str) -> dict[str, str]:
    """What the page says after each mention of a setting, up to the next one."""
    parts = re.split(r"\b(RELAY_[A-Z_]+)\b", text)
    said = dict.fromkeys(parts[1::2], "")
    for name, after in zip(parts[1::2], parts[2::2], strict=True):
        said[name] += after
    return said


def main() -> None:
    page = Path(os.environ["EVALS_WORKTREE"]) / "docs/configuration.md"
    said = entries(page.read_text(encoding="utf-8"))
    if sys.argv[1] == "listed":
        if lost := DEFAULTS.keys() - said.keys():
            sys.exit(f"the page lacks {', '.join(sorted(lost))}")
        return
    wrong = [
        name
        for name, default in DEFAULTS.items()
        if name in said and not re.search(rf"(?<!\d){default}(?!\d)", said[name])
    ]
    if wrong:
        sys.exit(f"the page doesn't give the default of {', '.join(wrong)}")


if __name__ == "__main__":
    main()
