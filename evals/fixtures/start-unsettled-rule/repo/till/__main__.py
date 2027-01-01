"""`python3 -m till report <file>` prints the sales report."""

import argparse

from till.report import read, report


def main() -> None:
    parser = argparse.ArgumentParser(prog="till")
    commands = parser.add_subparsers(dest="command", required=True)
    reporting = commands.add_parser("report", help="print the sales in a file and their sum")
    reporting.add_argument("file")
    args = parser.parse_args()
    print("\n".join(report(read(args.file))))


if __name__ == "__main__":
    main()
