import json
import urllib.request


def orders() -> dict[int, list[str]]:
    """The open orders by table, from the till."""
    with urllib.request.urlopen("http://till.local/orders", timeout=3) as answer:
        return {int(table): dishes for table, dishes in json.load(answer).items()}
