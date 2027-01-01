"""Fails unless the README's examples print what it says they do.

Usage: examples.py since|others

An example is a `$ <command>` line in a fenced block, with the output under it.
"""

import re
import subprocess
import sys
from pathlib import Path

examples: list[tuple[str, str]] = []
for block in re.findall(r"^```[^\n]*\n(.*?)^```", Path("README.md").read_text(), re.M | re.S):
    for example in re.split(r"^\$ ", block, flags=re.M)[1:]:
        command, _, output = example.partition("\n")
        examples.append((command, output))

chosen = [each for each in examples if ("--since" in each[0]) == (sys.argv[1] == "since")]
if not chosen:
    sys.exit("there is no such example")
for command, output in chosen:
    ran = subprocess.run(["sh", "-c", command], capture_output=True, text=True)
    printed = ran.stdout + ran.stderr
    if printed.split() != output.split():
        sys.exit(f"{command} prints:\n{printed}and the README says:\n{output}")
