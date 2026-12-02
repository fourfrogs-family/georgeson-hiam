#!/usr/bin/env python3
"""Trim solid-black microfilm edges from record images, in place.

Usage:  python3 tools/trim_film_edges.py [--apply] [folder]
Without --apply it only lists what it would trim.

Rules (see the project doc claude/site-build-rules.md):
- only strips rows/columns that are at least 80% black, from the outer edges inward;
- skips photographs (portrait, gravestone, photo, flag, homestead, sign in the file name);
- skips any file listed in KEEP_AS_IS (for example pages whose black strip carries an archive credit line);
- only touches an image when an edge is at least 2.5% of its width or height;
- keeps the file name, so links do not break.
A page filmed crooked, or with a black gap in the middle, still needs a hand re-cut.
"""
import glob, os, re, sys
import numpy as np
from PIL import Image

SKIP = re.compile(r'portrait|gravestone|photo|flag|homestead|sign_', re.I)
KEEP_AS_IS = re.compile(r'^18\d\d Jutrosin')   # archive credit sits on the black strip

def edge(a, axis, rev):
    dark = (a < 55).mean(axis=axis)
    if rev: dark = dark[::-1]
    n = 0
    for d in dark:
        if d > 0.80: n += 1
        else: break
    return n

def box_for(im):
    a = np.asarray(im.convert('L')); h, w = a.shape
    t, b, l, r = edge(a, 1, False), edge(a, 1, True), edge(a, 0, False), edge(a, 0, True)
    if t + b >= h * 0.6 or l + r >= w * 0.6: return None
    a2 = a[t:h - b, l:w - r]
    t2, b2, l2, r2 = edge(a2, 1, False), edge(a2, 1, True), edge(a2, 0, False), edge(a2, 0, True)
    box = (l + l2, t + t2, w - r - r2, h - b - b2)
    cut = max(box[0] / w, box[1] / h, (w - box[2]) / w, (h - box[3]) / h)
    return box if cut >= 0.025 else None

def main():
    args = [x for x in sys.argv[1:] if x != '--apply']; apply = '--apply' in sys.argv
    folder = args[0] if args else '.'
    n = 0
    for f in sorted(sum((glob.glob(os.path.join(folder, e)) for e in ('*.jpg', '*.jpeg', '*.png')), [])):
        name = os.path.basename(f)
        if SKIP.search(name) or KEEP_AS_IS.search(name): continue
        im = Image.open(f); box = box_for(im)
        if not box: continue
        n += 1; print(('trimmed ' if apply else 'would trim ') + name, im.size, '->', (box[2] - box[0], box[3] - box[1]))
        if apply:
            c = im.crop(box)
            if name.lower().endswith('.png'): c.save(f)
            else: c.convert('RGB').save(f, quality=93, subsampling=0)
    print(n, 'image(s)')

if __name__ == '__main__': main()
