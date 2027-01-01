"""Settings, read from the environment.

RELAY_PORT     the port to listen on (8080)
RELAY_TIMEOUT  seconds to wait for a shop (30)
RELAY_BATCH    webhooks sent at once (10)
"""

import os

PORT = int(os.environ.get("RELAY_PORT", "8080"))
TIMEOUT = int(os.environ.get("RELAY_TIMEOUT", "45"))
BATCH = int(os.environ.get("RELAY_BATCH", "25"))
LOG_LEVEL = os.environ.get("RELAY_LOG_LEVEL", "info")
