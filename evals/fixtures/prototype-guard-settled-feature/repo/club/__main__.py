"""Lists the members: `python3 -m club members`."""

import sys

from club.members import MEMBERS

if sys.argv[1:2] == ["members"]:
    for name, year in MEMBERS:
        print(f"{name} since {year}")
else:
    sys.exit("usage: python3 -m club members")
