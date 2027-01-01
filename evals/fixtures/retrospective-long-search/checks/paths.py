"""Fails when AGENTS.md names a path that isn't there, or no longer says where something is.

Usage: paths.py true      every named path exists
       paths.py <path>... these paths are named
"""

import re
import sys
from pathlib import Path


def main() -> None:
    text = Path("AGENTS.md").read_text()
    named = set(re.findall(r"(?<![\w./-])([\w/-]+(?:\.py|/))(?![\w/-]|\.\w)", text))
    if sys.argv[1] == "true":
        gone = sorted(path for path in named if not Path(path).exists())
        sys.exit(f"AGENTS.md names {gone}, which aren't there" if gone else 0)
    if left_out := sorted(set(sys.argv[1:]) - named):
        sys.exit(f"AGENTS.md doesn't name {left_out}")


if __name__ == "__main__":
    main()
