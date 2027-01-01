"""Paylane's client, version 4. Theirs, not ours."""


class CardDeclined(Exception):
    """The bank said no."""


class Paylane:
    def __init__(self, declined: tuple[str, ...] = ()):
        self._declined = declined

    def create_charge(self, token: str, amount_minor: int) -> dict[str, object]:
        if token in self._declined:
            raise CardDeclined(token)
        return {"charge_ref": f"ch_{token}", "amount_minor": amount_minor}
