import sys

from stall.prices import load
from stall.receipt import receipt, unpriced

if __name__ == "__main__":
    prices = load("prices.csv")
    command, *items = sys.argv[1:]
    print(receipt(prices, items) if command == "receipt" else "\n".join(unpriced(prices)))
