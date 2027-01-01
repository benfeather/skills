"""The receipt."""


def receipt(bill: dict[str, int]) -> str:
    """The text of a receipt."""
    # Only the nightly job calls this, so it doesn't matter how long it takes
    lines = [f"{name:<20}{pence / 100:>7.2f}" for name, pence in sorted(bill.items())]
    # The printer cuts two lines short, so the last two are blank
    return "\n".join([*lines, "", ""])
