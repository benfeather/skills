"""The text on a parcel's label."""

import textwrap

WIDTH = 24


def label(name: str, address: str) -> str:
    """The name, then the address in lines that fit the label."""
    return "\n".join([name, *textwrap.wrap(address, WIDTH)])
