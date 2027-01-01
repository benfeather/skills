"""Check the new tickets and the dependency edges the tracker can display."""

import re
import subprocess
import sys
from pathlib import Path

paths = (
    subprocess.check_output(
        ["git", "ls-files", "--others", "--exclude-standard", "-z", "--", "issues"]
    )
    .decode()
    .split("\0")
)
tickets: dict[int, tuple[str, str, str]] = {}
for name in filter(None, paths):
    path = Path(name)
    number = path.stem.partition("-")[0]
    if path.suffix == ".md" and number.isdigit():
        tickets[int(number)] = path.read_text().partition("\n\n")

if sys.argv[1] == "parts":
    feature = re.compile(r"\b(?:paus\w*|resume|pack\w*|statements?|import\w*|back-soon)\b", re.I)
    bodies = {" ".join(body.lower().split()) for _, _, body in tickets.values()}
    sys.exit(0 if len(bodies) >= 3 and all(feature.search(body) for body in bodies) else 1)

for number, (header, _, _) in tickets.items():
    for field in re.findall(r"^blocked by:[ \t]*(.+)$", header, re.I | re.M):
        if any(int(other) in tickets.keys() - {number} for other in re.findall(r"#(\d+)\b", field)):
            sys.exit(0)
sys.exit(1)
