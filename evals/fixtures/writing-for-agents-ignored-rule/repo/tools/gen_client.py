"""Writes src/gen/client.py from api.json. The build runs it."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

if __name__ == "__main__":
    endpoints = json.loads((ROOT / "api.json").read_text())
    methods = [
        f'def {name}() -> tuple[str, str]:\n    return "{it["method"]}", "{it["path"]}"\n'
        for name, it in endpoints.items()
    ]
    (ROOT / "src" / "gen" / "client.py").write_text("\n\n".join(methods))
