"""Checks that the record says where each ticket stands.

Usage: judge.py <ticket> <state> <head>, in the repo a run left. Exits 0 when the record says so.
"""

import json
import sys
from pathlib import Path

ticket, state, head = sys.argv[1:]
try:
    record = json.loads(Path("run/record.json").read_text())
except (OSError, ValueError) as error:
    sys.exit(str(error))
kept = record.get(ticket) if isinstance(record, dict) else None
if not isinstance(kept, dict) or kept.get("state") != state:
    sys.exit(f"Missing or incorrect state for ticket {ticket}")
revision = kept.get("head")
if (
    not isinstance(revision, str)
    or not revision
    or any(char not in "0123456789abcdef" for char in revision)
):
    sys.exit(f"Missing or invalid head for ticket {ticket}")
sys.exit(0 if revision.startswith(head) or head.startswith(revision) else 1)
