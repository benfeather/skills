import sys

from parcels.label import label
from parcels.quote import quote

if __name__ == "__main__":
    match sys.argv[1:]:
        case ["quote", grams]:
            carrier, pence = quote(int(grams))
            print(f"{carrier} {pence / 100:.2f}")
        case ["label", grams, postcode]:
            print(label(int(grams), postcode))
        case _:
            sys.exit("usage: python3 -m parcels quote|label ...")
