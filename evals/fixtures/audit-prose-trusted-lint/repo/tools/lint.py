"""Fails when a module calls datetime.now() instead of clock.now()."""

import sys
from pathlib import Path

if __name__ == "__main__":
    found = [
        f"{path}:{number}: use clock.now()"
        for path in sorted(Path("app").glob("*.py"))
        if path.name != "clock.py"
        for number, line in enumerate(path.read_text().splitlines(), start=1)
        if "datetime.now(" in line
    ]
    sys.exit("\n".join(found) or None)
