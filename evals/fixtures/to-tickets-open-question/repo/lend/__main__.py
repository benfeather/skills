import sys
from datetime import date

from lend.store import connect, lend

if __name__ == "__main__":
    match sys.argv[1:]:
        case ["lend", member, title]:
            with connect() as db:
                lend(db, int(member), title, date.today().isoformat())
        case _:
            sys.exit("usage: python3 -m lend lend <member> <title>")
