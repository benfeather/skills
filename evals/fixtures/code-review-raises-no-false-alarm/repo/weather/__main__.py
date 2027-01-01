import sys
from pathlib import Path

from weather.store import NoReadings, load

try:
    print(f"{len(load(Path(sys.argv[1])))} readings")
except NoReadings:
    print("Nothing measured yet.")
