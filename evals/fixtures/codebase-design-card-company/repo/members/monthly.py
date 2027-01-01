"""The monthly run."""

from paylane import CardDeclined, Paylane


def run(client: Paylane, cards: dict[str, str]) -> dict[str, str | None]:
    """Each member's payment reference, or None for a card that was declined."""
    references: dict[str, str | None] = {}
    for member, card in cards.items():
        try:
            references[member] = str(client.create_charge(card, 3000)["charge_ref"])
        except CardDeclined:
            references[member] = None
    return references
