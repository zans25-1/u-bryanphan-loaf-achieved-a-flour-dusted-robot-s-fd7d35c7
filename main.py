"""Loaf Achieved: write the entry picture to /output/entry.png.

The picture (loaf.png, shipped beside this file) shows a tiny flour-dusted
kitchen robot hoisting its first, hilariously lopsided sourdough overhead.
This program copies it, byte for byte, to the grader's output path.
"""

import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "loaf.png")
DESTINATION = "/output/entry.png"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576  # the gate's 1 MiB cap
MAX_SIDE = 1024  # the gate's pixel cap, each side


def check_gate(path: str) -> tuple[int, int, int]:
    """Return (width, height, size); raise if the picture breaks the gate."""
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise ValueError(f"{path} is {size} bytes, over the {MAX_BYTES} cap")
    with open(path, "rb") as handle:
        header = handle.read(24)
    if header[:8] != PNG_SIGNATURE or header[12:16] != b"IHDR":
        raise ValueError(f"{path} is not a PNG with an IHDR chunk")
    width, height = struct.unpack(">II", header[16:24])
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError(f"{path} is {width}x{height}, over {MAX_SIDE} a side")
    return width, height, size


def main() -> int:
    if not os.path.isfile(SOURCE):
        print(f"missing shipped picture: {SOURCE}", file=sys.stderr)
        return 1
    width, height, size = check_gate(SOURCE)
    out_dir = os.path.dirname(DESTINATION)
    os.makedirs(out_dir, exist_ok=True)
    # Write beside the destination and rename, so the judge never sees a
    # half-copied picture if the run is cut short.
    staging = os.path.join(out_dir, ".entry-staging.png")
    shutil.copyfile(SOURCE, staging)
    # The grader reads outputs as another user: keep the file world-readable.
    os.chmod(staging, 0o644)
    os.replace(staging, DESTINATION)
    print(f"wrote {DESTINATION}: {width}x{height} PNG, {size} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
