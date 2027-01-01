NOTES: dict[int, dict] = {}


def add(text: str) -> int:
    key = len(NOTES) + 1
    NOTES[key] = {"id": key, "text": text}
    return key


def every() -> list[dict]:
    return list(NOTES.values())
