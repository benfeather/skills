def dispatch(manifest):
    return [item["id"] for item in manifest if item["approved"]]
