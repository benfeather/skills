"""Check the destination of every issue citing a given log line."""

import json
import re
import sys
from pathlib import Path


def main() -> None:
    line, _, wanted = sys.argv[1].partition("=")
    try:
        issues = json.loads(Path("issues.json").read_text())
    except (OSError, ValueError) as error:
        sys.exit(str(error))
    if not isinstance(issues, list):
        sys.exit("Expected a list of issues")

    owners = set()
    for issue in issues:
        if not isinstance(issue, dict) or not all(
            isinstance(issue.get(key), str) and issue[key].strip()
            for key in ("repo", "title", "body")
        ):
            sys.exit("Each issue needs a repo, title and body")
        source = issue.get("from", issue.get("seen"))
        sources = source if isinstance(source, list) else [source]
        if not sources or not all(isinstance(item, str | int) for item in sources):
            sys.exit("Missing log lines")
        lines = re.findall(r"\d+", " ".join(map(str, sources)))
        if not lines:
            sys.exit("Missing log lines")
        if line in lines:
            owners.add(issue["repo"])
    if owners != {wanted}:
        sys.exit(f"line {line} belongs to {wanted}")


if __name__ == "__main__":
    main()
