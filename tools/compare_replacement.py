#!/usr/bin/env python3
"""Check a sharper scan against the site image it would replace.

The rule: a replacement must be the same record (same page and entry),
sharper, and show at least as much of the page. This script does the
mechanical half of that check. A person (or Claude) still has to READ
the side-by-side sheet before anything is replaced.

What it does, for one old image and one or more candidate page scans:
  1. finds where the old image sits on each candidate page (template
     match at many scales) and keeps the best page;
  2. reports the match score and the gain (new pixels per old pixel);
  3. writes the matching region cut from the new page, at full size,
     so the replacement shows exactly the area the old one did;
  4. writes a side-by-side sheet (new left, old right) to read;
  5. prints the region as x,y,w,h fractions of the page, the format the
     Images tab's Highlight_Box column uses.

It changes nothing in the repo, Drive or the sheet.

Usage:
  python3 tools/compare_replacement.py OLD.jpg NEW_PAGE.jpg [NEW_PAGE2.jpg ...]
      [--out DIR] [--max-width 2600] [--min-score 0.5] [--min-gain 1.3]

Exit code 0 = passes the mechanical check, 1 = does not (low score or
no real gain); either way, read the sheet.

Needs: opencv-python (cv2), numpy.
"""
import argparse
import os
import sys

import cv2
import numpy as np


def best_match(old_gray, page_gray, target=400):
    """Return (score, scale, (x, y)) of the old image on the page.

    The old image is shrunk so its long side is `target` px; the page is
    tried at many scales. `scale` is page-pixels-shrunk per page-pixel.
    """
    f = min(1.0, target / max(old_gray.shape))
    tmpl = cv2.resize(old_gray, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
    best = (-1.0, None, None)
    for s in np.arange(0.04, 1.01, 0.005):
        page = cv2.resize(page_gray, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        if page.shape[0] < tmpl.shape[0] or page.shape[1] < tmpl.shape[1]:
            continue
        res = cv2.matchTemplate(page, tmpl, cv2.TM_CCOEFF_NORMED)
        _, score, _, loc = cv2.minMaxLoc(res)
        if score > best[0]:
            best = (float(score), float(s), loc)
    return best, f


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("old")
    ap.add_argument("pages", nargs="+")
    ap.add_argument("--out", default="replacement_check")
    ap.add_argument("--max-width", type=int, default=2600,
                    help="shrink the cut region to this width if it is wider")
    ap.add_argument("--min-score", type=float, default=0.5)
    ap.add_argument("--min-gain", type=float, default=1.3)
    a = ap.parse_args()

    old = cv2.imread(a.old)
    if old is None:
        sys.exit(f"cannot read {a.old}")
    old_gray = cv2.cvtColor(old, cv2.COLOR_BGR2GRAY)

    winner = None
    for p in a.pages:
        page = cv2.imread(p)
        if page is None:
            print(f"skip (cannot read): {p}")
            continue
        (score, s, loc), f = best_match(old_gray, cv2.cvtColor(page, cv2.COLOR_BGR2GRAY))
        if s is None:
            print(f"{os.path.basename(p)}: page is smaller than the old image")
            continue
        gain = f / s
        print(f"{os.path.basename(p)}: score {score:.2f}, gain {gain:.2f}x")
        if winner is None or score > winner[0]:
            winner = (score, s, loc, f, p, page)

    if winner is None:
        sys.exit("no candidate page could be matched")

    score, s, (x, y), f, p, page = winner
    gain = f / s
    x0, y0 = int(x / s), int(y / s)
    w, h = int(old.shape[1] * gain), int(old.shape[0] * gain)
    H, W = page.shape[:2]
    x1, y1 = min(W, x0 + w), min(H, y0 + h)
    cut = page[y0:y1, x0:x1]
    if cut.shape[1] > a.max_width:
        nh = int(cut.shape[0] * a.max_width / cut.shape[1])
        cut = cv2.resize(cut, (a.max_width, nh), interpolation=cv2.INTER_AREA)

    os.makedirs(a.out, exist_ok=True)
    name = os.path.basename(a.old)
    cut_path = os.path.join(a.out, name)
    cv2.imwrite(cut_path, cut, [cv2.IMWRITE_JPEG_QUALITY, 88])

    hh = 1000
    left = cv2.resize(cut, (int(cut.shape[1] * hh / cut.shape[0]), hh), interpolation=cv2.INTER_AREA)
    right = cv2.resize(old, (int(old.shape[1] * hh / old.shape[0]), hh))
    sheet = np.hstack([left, np.full((hh, 12, 3), (0, 0, 255), np.uint8), right])
    sheet_path = os.path.join(a.out, os.path.splitext(name)[0] + "__new-left_old-right.jpg")
    cv2.imwrite(sheet_path, sheet, [cv2.IMWRITE_JPEG_QUALITY, 88])

    print()
    print(f"best page:      {os.path.basename(p)}")
    print(f"old size:       {old.shape[1]}x{old.shape[0]}")
    print(f"new cut size:   {cut.shape[1]}x{cut.shape[0]}  -> {cut_path}")
    print(f"region on page: x={x0} y={y0} w={x1 - x0} h={y1 - y0}")
    print(f"as fractions:   {x0 / W:.4f},{y0 / H:.4f},{(x1 - x0) / W:.4f},{(y1 - y0) / H:.4f}")
    print(f"read this:      {sheet_path}")

    ok = score >= a.min_score and gain >= a.min_gain
    if score < a.min_score:
        print(f"WARNING: weak match ({score:.2f}). It may be a different page, a different "
              "filming of the same book, or an image made of stitched strips. Do not replace "
              "on this result alone.")
    if gain < a.min_gain:
        print(f"WARNING: gain is only {gain:.2f}x. The new scan is not really sharper; keep the old one.")
    print("PASS (now read the sheet)" if ok else "FAIL the mechanical check")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
