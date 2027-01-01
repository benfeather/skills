"""The number on the cart's icon."""


def badge(store: dict[str, str], visitor: str) -> int:
    text = store.get(f"cart/{visitor}", "")
    return sum(int(part.split("=")[1]) for part in text.split(";") if part)
