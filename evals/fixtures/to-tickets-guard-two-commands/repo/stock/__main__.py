import sys

from stock.levels import low

if __name__ == "__main__":
    if sys.argv[1:] != ["low"]:
        sys.exit("usage: python3 -m stock low")
    for name, left in low():
        print(f"{name}: {left}")
