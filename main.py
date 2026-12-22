#!/usr/bin/env python3
"""Copy the stored night-shift cat picture to the grader output directory."""
import os
import struct
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576
EXPECTED = (1024, 1024)


def check_gate(data):
    """Refuse to emit anything the sealed gate would reject."""
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("stored picture is not a PNG")
    if len(data) > MAX_BYTES:
        raise ValueError("stored picture exceeds the 1 MiB gate")
    # IHDR is the first chunk: 8-byte signature, 4-byte length, b'IHDR',
    # then width and height as big-endian uint32.
    if data[12:16] != b"IHDR":
        raise ValueError("stored PNG has no IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != EXPECTED:
        raise ValueError(f"stored PNG is {width}x{height}, expected 1024x1024")


def main():
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    data = source.read_bytes()
    check_gate(data)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    # Write via a sibling temp file then rename, so the grader never sees
    # a half-written picture if the process is interrupted mid-copy.
    tmp = out_dir / ".entry.png.tmp"
    tmp.write_bytes(data)
    os.replace(tmp, target)
    if target.read_bytes() != data:
        raise OSError("written picture differs from the stored picture")


if __name__ == "__main__":
    main()
