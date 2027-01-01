"""The seats being held."""


class NotHeldError(Exception):
    """The seat isn't held."""


class Holds:
    def __init__(self) -> None:
        self._seats: dict[str, str] = {}

    def hold(self, seat: str, visitor: str) -> None:
        """Holds a seat for a visitor."""
        self._seats[seat] = visitor

    def is_held(self, seat: str) -> bool:
        """Whether anyone holds the seat."""
        return seat in self._seats

    def release(self, seat: str) -> None:
        """Frees a seat."""
        if seat not in self._seats:
            raise NotHeldError(seat)
        del self._seats[seat]
