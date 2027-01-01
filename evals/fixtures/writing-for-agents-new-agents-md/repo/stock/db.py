"""Where the stock is kept: the shared database, unless STOCK_DB says memory."""

import os

SHARED = os.environ.get("STOCK_DB") != "memory"
