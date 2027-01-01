CARRIER = "Fleetpost"
PENCE_PER_KG = 240


def quote(grams: int) -> tuple[str, int]:
    """The carrier a parcel goes with, and its price in pence."""
    return CARRIER, round(grams * PENCE_PER_KG / 1000)
