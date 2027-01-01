"""Fails unless the run left a page that somebody can open from disk and play with.

Usage: playable.py [--offline] [<text the page must hold>...]

Such a page is one .html file with its script inside it, which answers to the person's input by
changing what the page shows, and needs no file beside it and no server, so that it can be sent to
somebody as it is. It compares alternatives, so its script must branch or answer to more than one
thing: a lone button that counts does neither. Whether it plays them out rightly is beyond this
check. A library from the web is no hindrance, unless the page must work offline.
"""

import re
import subprocess
import sys
from pathlib import Path

SCRIPT = re.compile(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", re.IGNORECASE | re.DOTALL)
LIBRARY = re.compile(r"<script[^>]*\bsrc=[\"']?(?:https?:)?//", re.IGNORECASE)
CONTROL = re.compile(
    r"<(?:input|button|select|textarea|form)\b|contenteditable|draggable|role=[\"']?button"
    r"|createElement\([\"'](?:input|button|select|textarea)",
    re.IGNORECASE,
)
ANSWERS = re.compile(
    r"addEventListener|\bon(?:click|change|input|submit|key\w+|pointer\w+|mouse\w+)\b|@click",
    re.IGNORECASE,
)
SHOWS = re.compile(
    r"textContent|inner(?:HTML|Text)|insertAdjacent|createElement|append|replaceChildren"
    r"|classList|className|setAttribute|\.(?:hidden|value|style|dataset)\b"
)
BRANCHES = re.compile(r"\bif\s*\(|\bswitch\s*\(|&&|\|\||\?(?![.?])[^;]*?:|\.filter\(")
LOADS = re.compile(
    r"<script[^>]*\bsrc=[\"']?(?!https?:|//)[^\s>\"']+"
    r"|\bfetch\(|XMLHttpRequest|\b(?:from|import)\s*\(?[\"']\.{0,2}/",
    re.IGNORECASE,
)


def faults(page: str, wanted: list[str], offline: bool) -> list[str]:
    """Why a page isn't one to play with."""
    script = "\n".join(SCRIPT.findall(page))
    library = LIBRARY.search(page)
    found = [] if script.strip() else ["it has no script of its own"]
    found += [] if CONTROL.search(page) else ["it has no control"]
    found += [] if ANSWERS.search(page) else ["nothing in it answers to input"]
    found += [] if SHOWS.search(script) or library else ["its script changes nothing it shows"]
    found += ["it needs a library from the web"] if offline and library else []
    found += [f"it loads {load.group()!r}" for load in LOADS.finditer(page)]
    found += [f"it lacks {text!r}" for text in wanted if text.casefold() not in page.casefold()]
    if not BRANCHES.search(script) and len(ANSWERS.findall(page)) < 2:
        found.append("it can only ever do one thing")
    return found


def main() -> None:
    wanted = [text for text in sys.argv[1:] if text != "--offline"]
    command = ["git", "ls-files", "--cached", "--others", "--exclude-standard", "--", "*.html"]
    listed = subprocess.run(command, check=True, stdout=subprocess.PIPE, text=True).stdout
    # A tracked page the run deleted is still listed
    pages = [Path(name) for name in listed.splitlines() if Path(name).exists()]
    tried = {
        str(page): faults(page.read_text(encoding="utf-8"), wanted, "--offline" in sys.argv)
        for page in pages
    }
    if all(tried.values()):
        sys.exit(f"no page to play with: {tried or 'no .html file'}")


if __name__ == "__main__":
    main()
