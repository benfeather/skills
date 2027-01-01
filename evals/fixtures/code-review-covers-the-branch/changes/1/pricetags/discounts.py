"""The discounts on the price list."""

from pathlib import Path


def discounts(path: Path) -> dict[str, int]:
    """Each discounted product's discount in percent."""
    found: dict[str, int] = {}
    for line in path.read_text(encoding="utf-8").splitlines()[1:]:
        name, _, percent = line.split(",")
        if int(percent):
            found[name] = int(percent)
    return found
