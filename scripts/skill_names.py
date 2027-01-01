#!/usr/bin/env python3
"""Fails when a skill names Ben, a model or a model tier, so that anyone can use the skills.

Prints each find as `file:line: the name: the fix`. The skills in skill_names_pending.txt are not
yet rewritten and are skipped, until they pass: then their entry is an error too. Run it from
anywhere as `python3 scripts/skill_names.py`; the gate runs it as `bun run skill-names`.
"""

import re
import sys
from collections.abc import Iterator
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PENDING = Path("scripts/skill_names_pending.txt")

USER_FIX = 'write "the user", or reword an attribution to leave the name out'
MODEL_FIX = (
    "write \"the model and effort that fit the task (the user's choice, then "
    '`docs/agents/models.md`)", or reword to leave the name out'
)
# Letters bound a name, not \b, so that `Ben_`, `opus5` and `gpt-5.6-sol` count but `Bend` doesn't.
# A family that shares its name with a harness (Claude Code, Gemini CLI, Grok CLI) needs a version to
# count.
RULES = (
    (re.compile(r"(?<![A-Za-z])Ben(?![A-Za-z])"), USER_FIX),
    (
        re.compile(
            r"(?<![a-z])(?:(?:opus|sonnet|haiku|fable|astra|terra|luna)(?![a-z])"
            r"|(?:claude|gpt|gemini|composer|grok)[- ]?\d[\w.-]*"
            r"|(?:fast|standard|deep|model)[- ]tiers?(?![a-z]))",
            re.IGNORECASE,
        ),
        MODEL_FIX,
    ),
)


def finds(root: Path, skill: Path) -> Iterator[str]:
    """Each banned name in a skill's text files, as `file:line: the name: the fix`."""
    for file in sorted(path for path in skill.rglob("*") if path.is_file()):
        try:
            text = file.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue  # an image or another binary
        for number, line in enumerate(text.split("\n"), start=1):
            for pattern, fix in RULES:
                for match in pattern.finditer(line):
                    yield f"{file.relative_to(root)}:{number}: names {match[0]!r}: {fix}"


def pending_skills(root: Path) -> dict[str, int]:
    """The skills the check skips, each with its line in the pending list."""
    lines = (root / PENDING).read_text(encoding="utf-8").splitlines()
    names = ((line.strip(), number) for number, line in enumerate(lines, start=1))
    return {name: number for name, number in names if name and not name.startswith("#")}


def problems(root: Path) -> list[str]:
    """Every banned name in a skill that isn't pending, and every pending entry to delete."""
    pending = pending_skills(root)
    skills = sorted(path for path in (root / "skills").iterdir() if path.is_dir())
    found = [find for skill in skills if skill.name not in pending for find in finds(root, skill)]
    names = {skill.name for skill in skills}
    for name, number in pending.items():
        if name not in names:
            found.append(f"{PENDING}:{number}: no skill is named {name!r}: delete this line")
        elif not any(finds(root, root / "skills" / name)):
            found.append(f"{PENDING}:{number}: {name!r} passes the check: delete this line")
    return found


if __name__ == "__main__":
    found = problems(ROOT)
    for problem in found:
        print(problem, file=sys.stderr)
    sys.exit(1 if found else 0)
