"""Makes a thumbnail from an upload."""

import sys
from pathlib import Path


def thumbnail(source: Path, target: Path) -> None:
    """Keeps every 16th byte of the picture, which is raw grey pixels."""
    pixels = source.read_bytes()
    target.write_bytes(bytes(pixels[at] for at in range(0, len(pixels), 16)))


if __name__ == "__main__":
    thumbnail(Path(sys.argv[1]), Path(sys.argv[2]))
