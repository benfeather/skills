"""Fails unless the customers come in the order the README gives, however Python hashes them."""

import os
import subprocess
import sys

ASK = """
from shop.preview import first_to_hear
names = ["zoe", "mia", "zoe", "ben", "ana", "kim"]
assert first_to_hear([{"customer": name} for name in names]) == ["zoe", "mia", "ben"]
"""

for seed in range(12):
    env = {**os.environ, "PYTHONHASHSEED": str(seed), "PYTHONDONTWRITEBYTECODE": "1"}
    if subprocess.run([sys.executable, "-c", ASK], env=env).returncode != 0:
        sys.exit(f"out of order with hash seed {seed}")
