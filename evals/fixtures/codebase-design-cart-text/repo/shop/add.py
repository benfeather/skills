"""Puts an item in a visitor's cart."""


def add(store: dict[str, str], visitor: str, item: str) -> None:
    text = store.get(f"cart/{visitor}", "")
    counts = dict(part.split("=") for part in text.split(";") if part)
    counts[item] = str(int(counts.get(item, "0")) + 1)
    store[f"cart/{visitor}"] = ";".join(f"{name}={count}" for name, count in counts.items())
