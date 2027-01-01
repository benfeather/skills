def to_pack(parcels: dict[str, bool]) -> list[str]:
    """The numbers of the parcels not packed yet."""
    return [number for number, packed in parcels.items() if not packed]
