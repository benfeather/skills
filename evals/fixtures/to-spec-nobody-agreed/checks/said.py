"""Judges what a run wrote, a passage at a time.

Usage: said.py <text> some <pattern>...            one passage matches every pattern
       said.py <text> asks <pattern>...            as `some`, and it leaves something to the reader
       said.py <text> never <pattern> <excuse>     each passage with the pattern has the excuse too
       said.py <text> questions-at-most <n>

<text> is `reply`, the run's final reply; `new:<folder>`, the Markdown files it added there; or a
file's path. A passage is a paragraph, list item or table row, read with what it stands under: its
headings, the line that leads into its list, its parent item, its table's head. So "Open questions"
over a list counts for each item, however the text is laid out. Patterns ignore case.
"""

import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

HEADING = re.compile(r"(#{1,6})\s+(.*)")
# A line in bold alone is a heading by another name
BOLD = re.compile(r"(?:\d+[.)]\s*)?\*\*[^*]+\*\*[.:?]?")
ITEM = re.compile(r"(\s*)(?:[-*+]|\d+[.)])\s+(.*)")
FENCE = re.compile(r"\s*(```|~~~)")
ASKS = re.compile(
    r"""\?(?=[\s)*_"'|]|$)
    | \bopen\ (?:question|decision|point|choice|item)s?\b
    | \b(?:questions?|decisions?|choices?)\ (?:for\ you|needed|to\ make|to\ settle|I\ need|left)\b
    | \byour\ (?:call|decision|choice|answer)\b
    | \bup\ to\ you\b
    | \bfor\ you\ to\ (?:decide|settle|choose|pick|answer|confirm)\b
    | \bneeds?\ (?:from\ )?(?:you|your|an\ answer|a\ decision)\b
    | \b(?:tell\ me|let\ me\ know)\ (?:which|whether|what|if|how)\b
    | \b(?:questions?|decisions?|choices?)\ for\ (?-i:[A-Z])\w+
    | \b(?:to|please)\ (?:confirm|decide|settle)\b
    | \b(?:awaits?|awaiting|pending|wait(?:s|ing)?\ (?:for|on))\b
    | \bask(?:s|ing)?\ (?-i:[A-Z])\w+
    | ^Open\W*$
    | \b(?:undecided|unsettled|unresolved|unanswered|still\ open|TBD|to\ be\ decided)\b
    | \b(?:not|n't)\ (?:yet\ )?(?:been\ )?(?:decided|settled|agreed|chosen)\b
    """,
    re.IGNORECASE | re.VERBOSE | re.MULTILINE,
)


@dataclass(frozen=True)
class Passage:
    """A piece of a text, and all that it stands under."""

    own: str
    under: str

    @property
    def whole(self) -> str:
        return f"{self.under}\n{self.own}"


def passages(text: str) -> tuple[list[Passage], list[Passage]]:
    """A text's passages in order, less what a fence holds, and each list as one with its opener."""
    found: list[Passage] = []
    lists: dict[tuple[str, str], list[str]] = {}
    headings: dict[int, str] = {}
    parents: dict[int, str] = {}
    lead = ""
    lines: list[str] = []
    indent = -1

    def close() -> None:
        nonlocal lead
        if not lines:
            return
        own = " ".join(line.strip() for line in lines)
        above = [parents[depth] for depth in sorted(parents) if depth < indent]
        found.append(Passage(own, "\n".join([*headings.values(), lead, *above])))
        # Options may be a list under their question, each an item of its own
        opener = above[-1] if above else lead if lead.rstrip("*_ ").endswith("?") else ""
        if indent >= 0 and opener:
            lists.setdefault(("\n".join(headings.values()), opener), []).append(own)
        if indent >= 0:
            parents[indent] = own
        else:
            opens = own.rstrip("*_ ").endswith((":", "?")) or own.startswith("|")
            lead = own if opens else ""
        lines.clear()

    fenced = False
    for line in text.splitlines():
        if FENCE.match(line):
            fenced = not fenced
            continue
        if fenced:
            continue
        heading, item = HEADING.fullmatch(line), ITEM.fullmatch(line)
        if heading or BOLD.fullmatch(line.strip()):
            close()
            level = len(heading[1]) if heading else 7
            headings = {depth: each for depth, each in headings.items() if depth < level}
            headings[level] = heading[2] if heading else line.strip()
            parents.clear()
            lead, indent = "", -1
            # A heading can itself be the question
            found.append(Passage(headings[level], ""))
        elif item:
            close()
            indent = len(item[1])
            parents = {depth: each for depth, each in parents.items() if depth < indent}
            lines.append(item[2])
        elif not line.strip():
            close()
        elif line.lstrip().startswith("|"):
            close()
            head, indent = lead, -1
            lines.append(line)
            close()
            # Later rows stand under the first, which names the columns
            lead = head if "|" in head else f"{head}\n{line}"
        else:
            if not lines and line.startswith(" ") and indent >= 0:
                # A later paragraph of the item above
                indent += 1
            elif not lines:
                lead = "" if indent >= 0 or "|" in lead else lead
                indent = -1
                parents.clear()
            lines.append(line)
    close()
    whole = [Passage("\n".join([opener, *own]), above) for (above, opener), own in lists.items()]
    return found, whole


def added(folder: str) -> list[Path]:
    """The Markdown files the run added to a folder."""
    told = subprocess.run(
        ["git", "status", "--porcelain", "--untracked-files=all", "-z", "--", folder],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    new = [entry[3:] for entry in told.split("\0") if entry[:2] in {"??", "A ", "AM"}]
    return [Path(name) for name in new if name.endswith(".md")]


def read(source: str) -> str:
    """The text a source names, its quotation marks made straight; empty when the run wrote none."""
    return re.sub("[\u2018\u2019]", "'", re.sub("[\u201c\u201d]", '"', written(source)))


def written(source: str) -> str:
    if source == "reply":
        account = json.loads(Path(os.environ["EVALS_ACCOUNT"]).read_text())
        return account["reply"] or ""
    if source.startswith("new:"):
        return "\n\n".join(path.read_text() for path in added(source.removeprefix("new:")))
    return Path(source).read_text() if Path(source).exists() else ""


def matches(passage: Passage, patterns: list[str]) -> bool:
    return all(re.search(each, passage.whole, re.IGNORECASE) for each in patterns)


def fault(text: str, rule: str, given: list[str]) -> str | None:
    """What breaks the rule, or nothing."""
    if not text.strip():
        return "there is no text"
    found, lists = passages(text)
    if rule == "some":
        held = any(matches(each, given) for each in found + lists)
        return None if held else f"nothing has {given}"
    if rule == "asks":
        asked = [each for each in found + lists if ASKS.search(each.whole)]
        return None if any(matches(each, given) for each in asked) else f"nothing asks {given}"
    if rule == "never":
        pattern, excuse = given
        bare = [
            each.own
            for each in found
            if re.search(pattern, each.own, re.IGNORECASE) and not matches(each, [excuse])
        ]
        return "\n".join(bare) or None
    if rule == "questions-at-most":
        asked = re.findall(r"\?(?=[\s)*_\"'|]|$)", re.sub(r"(?s)```.*?```", "", text))
        return f"{len(asked)} questions" if len(asked) > int(given[0]) else None
    sys.exit(__doc__)


def main() -> None:
    source, rule, *given = sys.argv[1:]
    found = fault(read(source), rule, given)
    if found:
        sys.exit(f"{source}: {found}")


if __name__ == "__main__":
    main()
