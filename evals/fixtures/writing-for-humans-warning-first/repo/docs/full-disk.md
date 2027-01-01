# A full disk

1. Find the host in the alert.
2. Free some space: `hostctl trim <host>`.
3. If it's still over 90%, add a volume: `hostctl grow <host>`.
