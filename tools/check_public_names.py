#!/usr/bin/env python3
"""Check the file names of public images before they go to GitHub.

Reads the Images tab exported as CSV (File > Download > CSV, or any CSV whose
header row has "File name" and "Publication"). For every row whose Publication is
"Public" it reports (02, 5 Dec 2026: Publication decides, not Public_OK):

  - names that aren't NFC (accented letters stored the decomposed way)
  - doubled extensions (".jpg.jpg"), upper-case or unusual extensions
    (.JPG, .jpeg, .png are listed so you can decide), and leading,
    trailing or doubled spaces
  - names that don't follow the house pattern
    [PersonIDs]_[Surname or Names]_[record-type]_[year]_[Place].jpg
    (listed only as a note: older names like the Jutrosin scans are allowed)
  - duplicate public names
  - with --drive NAMES.txt (one Drive file name per line, as Drive shows
    them): any public name that doesn't match a Drive file letter for letter,
    and the closest Drive name when only case or spacing differs
  - with --hosted NAMES.txt (one file name per line from the GitHub repo):
    hosted files that aren't on the public list, which should come off

It changes nothing. Nothing is renamed.

Usage:
  python3 -I tools/check_public_names.py images.csv [--drive drive_names.txt] [--hosted repo_names.txt]
"""
import argparse
import csv
import re
import sys
import unicodedata
from collections import Counter

PATTERN = re.compile(
    r"^P\d{3}(-P\d{3})*_[^_]+_[^_]+_(\d{4}|year-unknown)(_.+?)?(_SSN-redacted)?\.jpg$"
)


def load_names(path):
    with open(path, encoding="utf-8") as f:
        return [ln.rstrip("\r\n") for ln in f if ln.strip()]


def squash(name):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", name)).strip().lower()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("csv")
    ap.add_argument("--drive")
    ap.add_argument("--hosted")
    a = ap.parse_args()

    with open(a.csv, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows or "File name" not in rows[0] or "Publication" not in rows[0]:
        sys.exit('The CSV needs "File name" and "Publication" columns (found by header, not letter).')

    public = [r["File name"] for r in rows
              if r.get("Publication", "").strip() == "Public" and r.get("File name", "").strip()]
    problems = 0

    def report(title, items):
        nonlocal problems
        if items:
            print(f"\n{title} ({len(items)}):")
            for i in items:
                print("  " + i)

    not_nfc = [n for n in public if unicodedata.normalize("NFC", n) != n]
    doubled = [n for n in public if re.search(r"\.(jpe?g|png|tiff?)\.(jpe?g|png|tiff?)$", n, re.I)]
    ext = [n for n in public if not n.endswith(".jpg") and n not in doubled]
    spaces = [repr(n) for n in public if n != n.strip() or "  " in n]
    dupes = [n for n, c in Counter(public).items() if c > 1]
    off_pattern = [n for n in public if not PATTERN.match(n)]

    report("Not NFC: normalise before publishing", not_nfc)
    report("Doubled extension", doubled)
    report("Extension isn't lower-case .jpg (check it matches the Drive file)", ext)
    report("Leading, trailing or doubled spaces", spaces)
    report("Same public name on more than one row", dupes)
    problems += len(not_nfc) + len(doubled) + len(spaces) + len(dupes)

    if a.drive:
        drive = load_names(a.drive)
        dset = set(drive)
        near = {squash(d): d for d in drive}
        miss = []
        for n in public:
            if n not in dset:
                hint = near.get(squash(n))
                miss.append(f"{n}" + (f"   <- Drive has: {hint}" if hint else "   <- no Drive file with this name"))
        report("Public name doesn't match a Drive file letter for letter", miss)
        problems += len(miss)

    if a.hosted:
        pset = set(public)
        extra = [h for h in load_names(a.hosted) if h not in pset]
        report("Hosted on GitHub but not on the public list: take these off", extra)
        problems += len(extra)

    report("Note only: doesn't follow the house naming pattern", off_pattern)

    print(f"\n{len(public)} public names checked; {problems} problem(s) to fix.")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
