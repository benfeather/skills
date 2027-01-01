"""Moves a guest's cart to the account they sign in to."""


def merge(store: dict[str, str], guest: str, account: str) -> None:
    counts: dict[str, int] = {}
    for visitor in (account, guest):
        for part in store.pop(f"cart/{visitor}", "").split(";"):
            if part:
                name, count = part.split("=")
                counts[name] = counts.get(name, 0) + int(count)
    store[f"cart/{account}"] = ";".join(f"{name}={count}" for name, count in counts.items())
