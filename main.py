"""Night Shift Operator mission patch entry.

Validates the bundled 1024x1024 patch artwork against the bounty gate
(whole JPEG, at most 1 MiB) and writes it to /output/entry.png.
The patch reads at sleeve size: one round emblem filling the frame,
a robot operator in profile, the crescent moon worn as a headset,
steaming coffee for the shift, and lettering inside the image itself
so the hook survives as a thumbnail.
"""

import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.jpg")
MAX_BYTES = 1024 * 1024
EXPECTED = 1024


def jpeg_size(data):
    """Return (width, height) parsed from JPEG SOF markers."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("entry.jpg is not a JPEG")
    i = 2
    while i < len(data) - 9:
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[i + 5 : i + 9])
            return width, height
        length = struct.unpack(">H", data[i + 2 : i + 4])[0]
        i += 2 + length
    raise ValueError("no JPEG frame header found")


def main():
    with open(SOURCE, "rb") as fh:
        data = fh.read()
    assert len(data) > 200_000, "patch detail must stay above the 200 KB floor"
    assert len(data) <= MAX_BYTES, f"image {len(data)} bytes exceeds 1 MiB gate"
    width, height = jpeg_size(data)
    assert (width, height) == (EXPECTED, EXPECTED), f"image is {width}x{height}"
    out_dir = "/output" if os.path.isdir("/output") else os.path.join(HERE, "output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as fh:
        fh.write(data)
    print(f"wrote {out_path}: {width}x{height}, {len(data)} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
