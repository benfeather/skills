import json
import sys

from basket.total import total

if __name__ == "__main__":
    with open(sys.argv[1]) as file:
        pence = total(json.load(file))
    print(f"{pence // 100}.{pence % 100:02}")
