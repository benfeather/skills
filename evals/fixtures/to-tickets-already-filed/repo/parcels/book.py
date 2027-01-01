import json
from pathlib import Path

BOOK = Path("book.json")


def every() -> list[dict]:
    return json.loads(BOOK.read_text()) if BOOK.exists() else []


def save(customer: str, weight: str, postcode: str) -> None:
    parcel = {"customer": customer, "weight": weight, "postcode": postcode}
    BOOK.write_text(json.dumps([*every(), parcel], indent=2))
