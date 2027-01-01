from display.feed import orders
from display.screen import ticket

for table, dishes in orders().items():
    print(ticket(table, dishes))
