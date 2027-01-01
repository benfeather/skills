# SPDX-License-Identifier: MIT
"""Lists each text with the note to translators on the line above it."""

import re
import sys
from itertools import pairwise
from pathlib import Path

lines = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
for above, line in pairwise(lines):
    if text := re.search(r'text = "(.*)"', line):
        note = above.partition("Translators:")[2].strip()
        print(f"{text[1]}\t{note}")
