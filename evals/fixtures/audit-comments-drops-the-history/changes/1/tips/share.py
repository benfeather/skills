"""Sharing out the tips."""


def share(tips: int, hours: dict[str, int]) -> dict[str, int]:
    """Each person's part of the tips in pence, by the hours they worked."""
    # Changed after Dana's review: used to split evenly
    # return {name: tips // len(hours) for name in hours}
    worked = sum(hours.values())
    # NEW: now rounds down instead of using round()
    parts = {name: tips * count // worked for name, count in hours.items()}
    # Pennies left over go to the charity box, which the staff voted for
    return parts
