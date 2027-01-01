def find(words: str, names: list[str]) -> list[str]:
    return [name for name in names if words.lower() in name.lower()]
