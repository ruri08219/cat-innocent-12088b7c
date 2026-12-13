"""Entry for make.fun bounty "One Image: The Cat Is Innocent".

Writes the entry image (entry.jpg, shipped in this repository) to
/output/entry.png as the judged-artifact harness requires. The gate
accepts a whole PNG or JPEG of at most 1 MiB and 1024x1024 pixels;
entry.jpg is a 1024x1024 JPEG of about 151 KB.
"""

import os
import sys


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.jpg")
    if not os.path.isfile(src):
        print(f"missing entry image: {src}", file=sys.stderr)
        return 1

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")

    with open(src, "rb") as f:
        data = f.read()
    if len(data) > 1_048_576:
        print(f"entry image too large: {len(data)} bytes", file=sys.stderr)
        return 1

    with open(dst, "wb") as f:
        f.write(data)

    print(f"wrote {dst} ({len(data)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
