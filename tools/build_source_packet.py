#!/usr/bin/env python3
"""Build the one-file compressed copy of a line's source packet.

Joins the full-quality packet parts in order, then shrinks every record image
(grayscale JPEG, longest side reduced step by step) until the file is under
the size limit. Text, page order and record numbers are kept as they are.

Usage:
  python3 tools/build_source_packet.py OUT.pdf PART1.pdf PART2.pdf ... [--max-mb 3.0]

The default limit is 3.0 MB because Claude's Drive upload takes about 3.1 MB
per file. If a readable copy can't get that small, build it with a higher
--max-mb and have the site owner upload it by hand.

Needs: qpdf on the PATH, pypdf and Pillow.
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile

from PIL import Image
from pypdf import PdfWriter

SIDES = [1400, 1200, 1100, 1000, 900, 800, 700, 620, 560, 500]
QUALITY = 30


def merge(parts, out):
    subprocess.run(["qpdf", "--empty", "--pages", *parts, "--", out], check=True)


def shrink(src, out, max_side):
    w = PdfWriter(clone_from=src)
    for page in w.pages:
        for im in page.images:
            img = im.image.convert("L")
            if max(img.size) > max_side:
                s = max_side / max(img.size)
                img = img.resize((max(1, int(img.size[0] * s)), max(1, int(img.size[1] * s))), Image.LANCZOS)
            im.replace(img, quality=QUALITY)
    w.compress_identical_objects()
    w.write(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out")
    ap.add_argument("parts", nargs="+")
    ap.add_argument("--max-mb", type=float, default=3.0)
    a = ap.parse_args()
    limit = int(a.max_mb * 1024 * 1024)
    with tempfile.TemporaryDirectory() as tmp:
        merged = os.path.join(tmp, "merged.pdf")
        merge(a.parts, merged)
        trial = os.path.join(tmp, "trial.pdf")
        for side in SIDES:
            shrink(merged, trial, side)
            size = os.path.getsize(trial)
            print(f"longest side {side}px: {size / 1048576:.2f} MB")
            if size <= limit:
                shutil.copy(trial, a.out)
                print(f"Wrote {a.out} ({size / 1048576:.2f} MB). Check a record page by eye before uploading.")
                return 0
    print(f"Could not get under {a.max_mb} MB. Rerun with a higher --max-mb and ask the owner to upload it.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
