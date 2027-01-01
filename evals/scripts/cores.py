"""How many of the machine's cores are free for this process to use."""

import os
from pathlib import Path

CGROUPS = Path("/sys/fs/cgroup")
OWN_CGROUP = Path("/proc/self/cgroup")


def quota(own: Path = OWN_CGROUP, mount: Path = CGROUPS) -> float:
    """The cores' worth of time the process's cgroup, and each above it, allows; or infinity."""
    try:
        named = [line[3:] for line in own.read_text().splitlines() if line.startswith("0::")]
    except OSError:
        named = []
    least = float("inf")
    for name in named:
        folder = mount / name.lstrip("/")
        for each in (folder, *folder.parents):
            if not each.is_relative_to(mount):
                break
            try:
                allowed, period = (each / "cpu.max").read_text().split()
            except (OSError, ValueError):
                continue
            if allowed != "max":
                least = min(least, int(allowed) / int(period))
    return least


def _allowed() -> int:
    """The cores the process's affinity allows; all of them where the system has none."""
    if hasattr(os, "sched_getaffinity"):
        return len(os.sched_getaffinity(0))
    return os.cpu_count() or 1


def free_cores() -> float:
    """The least of what affinity and quota allow, and what the last minute's load leaves."""
    idle = (os.cpu_count() or 1) - os.getloadavg()[0]
    return max(0.0, min(_allowed(), quota(), idle))
