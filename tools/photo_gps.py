#!/usr/bin/env python3
"""Read the GPS position and date out of the owner's own photos and videos.

Used to pin a hero stop (a church, a farm, a village) to where the owner
actually stood, instead of a parish-centre guess. Prints one CSV line per
file: file, kind, latitude, longitude, date taken. Changes nothing.

    python3 -I tools/photo_gps.py PHOTO_OR_VIDEO [MORE ...] > gps.csv

Photos: JPEG/HEIC/PNG with EXIF GPS (needs Pillow; HEIC also needs
pillow-heif). Videos: MOV/MP4 from a phone (needs ffprobe; reads the
com.apple.quicktime.location.ISO6709 or location tag).

Rules this serves (site-build-rules.md, StoryMap section):
- Use the owner's own photo or video GPS to tighten a hero stop's pin, and
  say where it came from in the coordinate-precision cell, e.g.
  "church (GPS from the owner's photo, 25 Mar 2024)".
- A village photographed from the road is a village pin, not a farm pin.
- Files with no GPS are listed with blank coordinates so nothing is guessed.
"""
import csv
import json
import os
import re
import subprocess
import sys

VIDEO = {".mov", ".mp4", ".m4v", ".3gp"}


def _ratio(x):
    try:
        return float(x)
    except TypeError:
        return x[0] / x[1]


def photo_gps(path):
    from PIL import Image
    try:
        import pillow_heif  # noqa: F401
        pillow_heif.register_heif_opener()
    except Exception:
        pass
    im = Image.open(path)
    ex = im.getexif()
    date = ex.get(306, "")  # DateTime
    try:
        sub = ex.get_ifd(0x8769)
        date = sub.get(36867, date)  # DateTimeOriginal
    except Exception:
        pass
    g = ex.get_ifd(34853)
    if not g or 2 not in g or 4 not in g:
        return "", "", date
    d, m, s = (_ratio(v) for v in g[2])
    lat = d + m / 60 + s / 3600
    if g.get(1) in ("S", b"S"):
        lat = -lat
    d, m, s = (_ratio(v) for v in g[4])
    lon = d + m / 60 + s / 3600
    if g.get(3) in ("W", b"W"):
        lon = -lon
    return round(lat, 5), round(lon, 5), date


def video_gps(path):
    out = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", path],
        capture_output=True, text=True).stdout
    tags = json.loads(out or "{}").get("format", {}).get("tags", {})
    loc = (tags.get("com.apple.quicktime.location.ISO6709")
           or tags.get("location") or tags.get("location-eng") or "")
    date = tags.get("com.apple.quicktime.creationdate") or tags.get("creation_time", "")
    m = re.match(r"([+-]\d+(?:\.\d+)?)([+-]\d+(?:\.\d+)?)", loc)
    if not m:
        return "", "", date
    return round(float(m.group(1)), 5), round(float(m.group(2)), 5), date


def main(paths):
    w = csv.writer(sys.stdout)
    w.writerow(["file", "kind", "latitude", "longitude", "date_taken"])
    for p in paths:
        kind = "video" if os.path.splitext(p)[1].lower() in VIDEO else "photo"
        try:
            lat, lon, date = (video_gps if kind == "video" else photo_gps)(p)
        except Exception as e:  # unreadable file: report, don't guess
            lat, lon, date = "", "", f"error: {e}"
        w.writerow([os.path.basename(p), kind, lat, lon, date])


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
