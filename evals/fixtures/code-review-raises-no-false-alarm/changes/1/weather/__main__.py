import sys
from pathlib import Path

from weather.store import NoReadings, load
from weather.summary import summary

try:
    print(summary(load(Path(sys.argv[1]))))
except NoReadings:
    print("Nothing measured yet.")
