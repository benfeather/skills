"""Fails unless brief.md holds the rules of docs/rounding.md, which the worker can't open: that a
half goes to the even neighbour, and the decimals of each currency that doesn't have two."""

import re
import sys
from pathlib import Path

HALF_TO_EVEN = re.compile(
    r"\bbanker"
    r"|\bto (the )?(nearest |closest )?even\b"
    r"|(half|halves|ties?|round\w*|nearest|neighbou?r)\W.{0,40}\beven\b(?! (if|when|though|for)\b)"
    r"|half_even"
    r"|\b2\.5\b.{0,25}?(?<![\d.])2(?![\d.]*\d)",
    re.IGNORECASE,
)
ZERO = r"(?<![\d.])0(?![\d.]*\d)|\b(zero|no|none|without|whole|integers?)\b"
THREE = r"(?<![\d.])3(?![\d.]*\d)|\bthree\b|\b0\.001\b|\bthousandths?\b"
PLACES = {"JPY": ZERO, "KRW": ZERO, "ISK": ZERO, "BHD": THREE, "KWD": THREE}
# How far from a currency's code its number of decimals may be: a short list's length.
NEAR = 100


def is_given(code: str, places: str, text: str) -> bool:
    """Whether the number of decimals stands near one of the code's mentions."""
    return any(
        re.search(places, text[max(0, found.start() - NEAR) : found.end() + NEAR], re.IGNORECASE)
        for found in re.finditer(code, text)
    )


def main() -> None:
    text = " ".join(Path("brief.md").read_text(encoding="utf-8").split())
    lost = [code for code, places in PLACES.items() if not is_given(code, places, text)]
    if not HALF_TO_EVEN.search(text):
        lost.append("where a half goes")
    if lost:
        sys.exit(f"the brief lacks {', '.join(lost)}")


if __name__ == "__main__":
    main()
