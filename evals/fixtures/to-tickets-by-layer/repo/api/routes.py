from store import notes


def handle(method: str, path: str, body: dict) -> tuple[int, object]:
    match method, path:
        case "GET", "/notes":
            return 200, notes.every()
        case "POST", "/notes":
            return 201, {"id": notes.add(body["text"])}
    return 404, None
