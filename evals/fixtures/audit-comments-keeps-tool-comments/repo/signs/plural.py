# SPDX-License-Identifier: MIT
"""Plurals."""


def plural(count: int, noun: str) -> str:
    return noun if count == 1 else f"{noun}s"
