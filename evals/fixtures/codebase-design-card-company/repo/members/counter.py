"""Paying at the counter."""

from paylane import CardDeclined, Paylane


def pay(client: Paylane, card: str, pence: int) -> str:
    """What the till's screen says."""
    try:
        charge = client.create_charge(card, pence)
    except CardDeclined:
        return "Card declined"
    return f"Paid, reference {charge['charge_ref']}"
