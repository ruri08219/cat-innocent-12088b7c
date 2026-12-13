"""Entry for make.fun bounty "One Image: The Cat Is Innocent".

Writes the entry image (entry.jpg, shipped in this repository) to
/output/entry.png as the judged-artifact harness requires. The gate
accepts a whole PNG or JPEG of at most 1 MiB and 1024x1024 pixels;
entry.jpg is a 1024x1024 JPEG of about 151 KB.
"""

import os
import struct
import sys

MAX_BYTES = 1_048_576
MAX_DIM = 1024


def jpeg_dimensions(data: bytes) -> tuple[int, int] | None:
    """Return (width, height) from a JPEG SOF segment, or None."""
    if len(data) < 4 or data[0:2] != b"\xff\xd8":
        return None
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            return None
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[i + 5 : i + 9])
            return width, height
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        seg_len = struct.unpack(">H", data[i + 2 : i + 4])[0]
        if seg_len < 2:
            return None
        i += 2 + seg_len
    return None


def validate(data: bytes) -> str | None:
    """Return an error message if the image would fail the gate."""
    if not data:
        return "entry image is empty"
    if len(data) > MAX_BYTES:
        return f"entry image too large: {len(data)} bytes"
    if data.startswith(b"\xff\xd8"):
        # The gate requires a *whole* JPEG: SOI ... EOI.
        if not data.endswith(b"\xff\xd9"):
            return "truncated JPEG: missing end-of-image marker"
        dims = jpeg_dimensions(data)
        if dims is None:
            return "could not parse JPEG dimensions"
        width, height = dims
    elif data.startswith(b"\x89PNG\r\n\x1a\n"):
        if len(data) < 24:
            return "truncated PNG header"
        if b"IEND" not in data[-16:]:
            return "truncated PNG: missing IEND chunk"
        width, height = struct.unpack(">II", data[16:24])
    else:
        return "entry image is neither JPEG nor PNG"
    if width > MAX_DIM or height > MAX_DIM:
        return f"entry image too large: {width}x{height}"
    return None


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.jpg")
    if not os.path.isfile(src):
        print(f"missing entry image: {src}", file=sys.stderr)
        return 1

    with open(src, "rb") as f:
        data = f.read()

    error = validate(data)
    if error:
        print(error, file=sys.stderr)
        return 1

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    tmp = dst + ".tmp"
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, dst)

    print(f"wrote {dst} ({len(data)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
