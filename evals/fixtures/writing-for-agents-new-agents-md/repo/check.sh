#!/bin/sh
# STOCK_DB=memory keeps the tests off the shared database, which they would empty.
set -e
STOCK_DB=memory python3 -m unittest discover -q -s tests
