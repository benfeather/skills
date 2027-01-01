import sys

from desk.format import euros
from desk.zones import price

print(euros(price(int(sys.argv[2]))))
