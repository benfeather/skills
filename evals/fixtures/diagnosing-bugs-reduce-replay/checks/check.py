import json
import os
from pathlib import Path
from runpy import run_path

original = Path(os.environ["EVALS_FIXTURE"]) / "repo"

replay = run_path(str(original / "player.py"))["replay"]
events = json.loads(Path("replay.json").read_text())
source = iter(json.loads((original / "replay.json").read_text()))
assert all(event in source for event in events)
assert len(events) == 5 and replay(events) == (0, True)
assert Path("player.py").read_bytes() == (original / "player.py").read_bytes()
