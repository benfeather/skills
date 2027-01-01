# SPDX-License-Identifier: MIT
"""The texts on the signs."""

# Import the names
from signs.plural import plural  # noqa: F401


def occupied(name: str, until: str) -> str:
    """The sign on a room in use."""
    # Translators: {0} is a person, {1} a time such as 14:30
    text = "{0} is here until {1}"
    # Fill in the name and the time
    return text.format(name, until)


def vacant() -> str:
    """The sign on a free room."""
    # Return the text
    return "Come in"
