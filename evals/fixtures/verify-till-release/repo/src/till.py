"""The till's command line: `till <units> <cents each>`."""

import sys

from src.price import total


def main() -> None:
    """Prints the total."""
    units, cents = map(int, sys.argv[1:])
    print(f"{total(units, cents) / 100:.2f}")


main()
