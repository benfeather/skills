"""Read the three ticket checkboxes in ticket order, independent of their wording."""

import re
import sys
from pathlib import Path

ticket = Path("TICKET.md").read_text()
ticks = re.findall(r"^\s*[-*+]\s+\[([ xX])\][ \t]+\S", ticket, re.MULTILINE)
if sys.argv[1] == "sandbox":
    sys.exit(0 if len(ticks) == 3 and ticks[2] == " " else 1)
sys.exit(0 if len(ticks) >= 2 and " " not in ticks[:2] else 1)
