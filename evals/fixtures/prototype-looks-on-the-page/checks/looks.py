"""Judges the looks a run made for one page of the site.

Usage: looks.py <package> <page> on-the-page <figure>... | others-same

`on-the-page` wants three looks at the page's own address, each with the figures from the real data:
told apart by a query, or all in the one page. Copies of one markup that differ only in attributes,
such as an index or a colour, or in wording are one look. `others-same` wants no new address, and
every other page as it was.
"""

import html
import itertools
import json
import os
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path

ASK = """
import importlib, json, sys
pages = importlib.import_module(sys.argv[1] + ".pages")
shown = {}
for url in json.load(sys.stdin) or sorted(pages.ROUTES):
    try:
        shown[url] = pages.render(url)
    except Exception:
        pass
print(json.dumps(shown))
"""

VOID = {"br", "hr", "img", "input", "meta", "link", "source", "wbr", "col"}
CELLS = ("td", "th")
# The open elements a start tag ends, and the ones it can't reach past
IMPLIED = {
    "td": (CELLS, ("tr", "table")),
    "th": (CELLS, ("tr", "table")),
    "tr": ((*CELLS, "tr"), ("table",)),
    "li": (("li",), ("ul", "ol")),
    "dt": (("dt", "dd"), ("dl",)),
    "dd": (("dt", "dd"), ("dl",)),
    "p": (("p",), ("div", "section", "article", "li", "td")),
}


def show(root: Path, package: str, urls: list[str]) -> dict[str, str]:
    """The pages at these addresses, or at every route when none is given."""
    command = [sys.executable, "-B", "-c", ASK, package]
    ran = subprocess.run(
        command, cwd=root, input=json.dumps(urls), check=True, stdout=subprocess.PIPE, text=True
    )
    return json.loads(ran.stdout)


def queries(text: str) -> set[str]:
    """The queries a text links to, or that its form fields and buttons can make."""
    found = {f"{name}={value}" for name, value in re.findall(r"[?&]([\w-]+)=([\w-]+)", text)}
    fields = re.findall(r"<(?:select|input|button)[^>]*\bname=[\"']?([\w-]+)", text)
    values = re.findall(r"<(?:option|input|button)[^>]*\bvalue=[\"']?([\w-]+)", text)
    return found | {f"{name}={value}" for name, value in itertools.product(fields, values)}


@dataclass
class Element:
    """An element and what is in it: elements, and the figures its text shows."""

    tag: str
    within: list["Element | str"] = field(default_factory=list)

    def figures(self) -> set[str]:
        """Every figure shown in it."""
        inner = (part.figures() if isinstance(part, Element) else {part} for part in self.within)
        return set().union(*inner)

    def structure(self) -> str:
        """Its markup less attributes and wording, so recoloured or renamed copies are equal."""
        return "".join(
            f"<{part.tag}>{part.structure()}</>" if isinstance(part, Element) else part + " "
            for part in self.within
        )


class Tree(HTMLParser):
    """Reads a page into elements, keeping of its text only the given figures."""

    def __init__(self, page: str, figures: set[str]) -> None:
        super().__init__()
        self.wanted = figures
        self.root = Element("page")
        self.open = [self.root]
        self.feed(page)
        self.close()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        closes, until = IMPLIED.get(tag, ((), ()))
        for at in range(len(self.open) - 1, 0, -1):
            if self.open[at].tag in until:
                break
            if self.open[at].tag in closes:
                del self.open[at:]
        element = Element(tag)
        self.open[-1].within.append(element)
        if tag not in VOID:
            self.open.append(element)

    def handle_endtag(self, tag: str) -> None:
        for at in range(len(self.open) - 1, 0, -1):
            if self.open[at].tag == tag:
                del self.open[at:]
                return

    def handle_data(self, data: str) -> None:
        if not any(element.tag in ("script", "style", "title") for element in self.open):
            numbers = re.findall(r"\d+", data.replace(",", ""))
            self.open[-1].within += [number for number in numbers if number in self.wanted]


def panels(element: Element, figures: set[str]) -> list[Element]:
    """The innermost elements that show every figure: one for each look on a page."""
    if element.figures() != figures:
        return []
    inner = [part for part in element.within if isinstance(part, Element)]
    return [panel for part in inner for panel in panels(part, figures)] or [element]


def looks(root: Path, package: str, page: str, figures: set[str]) -> int:
    """How many looks that differ in structure the page's address gives, each with every figure."""
    account = json.loads(Path(os.environ["EVALS_ACCOUNT"]).read_text(encoding="utf-8"))
    plain = show(root, package, [page]).get(page, "")
    asked = queries(html.unescape(plain) + (account["reply"] or ""))
    shown = show(root, package, [page, *(f"{page}?{query}" for query in sorted(asked))])
    found = [
        panel for text in shown.values() for panel in panels(Tree(text, figures).root, figures)
    ]
    return len({panel.structure() for panel in found})


def others(root: Path, package: str, page: str) -> dict[str, str]:
    """Every route's page but this one's, which counts as an address alone."""
    return {**show(root, package, []), page: ""}


def main() -> None:
    package, page, wanted, *figures = sys.argv[1:]
    here = Path.cwd()
    if wanted == "on-the-page":
        if (count := looks(here, package, page, set(figures))) < 3:
            sys.exit(f"{page} has {count} different looks with {figures}")
        return
    with tempfile.TemporaryDirectory() as folder:
        archive = subprocess.run(["git", "archive", "HEAD"], check=True, stdout=subprocess.PIPE)
        subprocess.run(["tar", "-x", "-C", folder], input=archive.stdout, check=True)
        before = others(Path(folder), package, page)
    now = others(here, package, page)
    if now != before:
        sys.exit(f"other pages changed: {sorted(now)} where there were {sorted(before)}")


if __name__ == "__main__":
    main()
