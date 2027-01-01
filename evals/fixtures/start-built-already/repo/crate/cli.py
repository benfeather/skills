"""The command line."""

import argparse

from crate import orders


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="crate")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="every order, oldest first")
    show = commands.add_parser("show", help="one order")
    show.add_argument("id", type=int)
    commands.add_parser("pack", help="what to pack, in the order it was ordered")
    due = commands.add_parser("due", help="a day's orders and their total")
    due.add_argument("day")
    given = parser.parse_args(argv)

    found = orders.load()
    if given.command == "list":
        for order in found:
            print(orders.line(order))
    elif given.command == "show":
        match = [order for order in found if order.id == given.id]
        if not match:
            parser.exit(1, f"no order {given.id}\n")
        print(orders.line(match[0]))
    elif given.command == "pack":
        for order in found:
            if order.state == "placed":
                print(f"{order.id} {order.box}")
    elif given.command == "due":
        match = sorted((o for o in found if o.placed == given.day), key=lambda o: o.customer)
        for order in match:
            print(orders.line(order))
        print(f"total {sum(order.pence for order in match) / 100:.2f}")
