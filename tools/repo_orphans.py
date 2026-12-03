#!/usr/bin/env python3
"""List image files in the site repo that have no row on the sheet's Images tab.

Every hosted image should match exactly one Images-tab row, letter for letter.
An extra file is usually one of these:
  - a byte-identical copy saved under a slightly different name
    (";" turned into "_", a "(1)" added by a download);
  - a second copy of a record that already has a row (a screenshot,
    a re-crop, an Ancestry index page next to the register page);
  - a picture that really needs its own row.
This script sorts them into those groups so the owner can decide. It changes
nothing: removing a file from the repo, adding a row or renaming is a separate,
approved step.

    python3 -I tools/repo_orphans.py images.csv [REPO_DIR]

images.csv is the Images tab exported as CSV; the "File name" column is found
by its header, not its letter. REPO_DIR defaults to the current folder.
"""
import csv
import hashlib
import os
import re
import sys
import unicodedata

IMG = (".jpg", ".jpeg", ".png", ".gif", ".webp")


def sha(path):
    h = hashlib.sha1()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def key(name):
    """Person-ID prefix and year, used to find a near-twin."""
    ids = re.match(r"((?:P\d{3}-?)+)_", name)
    year = re.search(r"(1[5-9]\d\d|20[0-2]\d)", name)
    return (ids.group(1).strip("-") if ids else None, year.group(1) if year else None)


def main(csv_path, repo="."):
    with open(csv_path, newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    col = rows[0].index("File name")
    sheet = {r[col] for r in rows[1:] if len(r) > col and r[col]}
    sheet_nfc = {unicodedata.normalize("NFC", n) for n in sheet}
    files = sorted(n for n in os.listdir(repo) if n.lower().endswith(IMG))
    hashes = {}
    for n in files:
        hashes.setdefault(sha(os.path.join(repo, n)), []).append(n)
    orphans = [n for n in files if n not in sheet]
    if not orphans:
        print("Every repo image has an Images-tab row.")
        return
    print(f"{len(orphans)} repo image(s) with no Images-tab row:\n")
    for n in orphans:
        p = os.path.join(repo, n)
        twins = [t for t in hashes[sha(p)] if t != n and t in sheet]
        if unicodedata.normalize("NFC", n) in sheet_nfc:
            verdict = "ACCENT FORM: same name as a row once normalised to NFC; git mv to the NFC name"
        elif twins:
            verdict = f"EXACT COPY of {twins[0]} (has a row): safe to remove from the repo"
        else:
            ids, year = key(n)
            near = [s for s in sheet if ids and key(s) == (ids, year)] if ids else []
            loose = [s for s in sheet if ids and ids.split("-")[0] in s and year and year in s] if not near else []
            if near or loose:
                verdict = "OTHER COPY of a record with a row? compare by eye: " + "; ".join(sorted(near or loose)[:3])
            else:
                verdict = "NO MATCH: needs its own Images row, or the owner says it comes off"
        print(f"- {n}\n    {verdict}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(*sys.argv[1:3])
