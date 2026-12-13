#!/usr/bin/env python3
"""Stories never describe people relative to the reader (Halley, 13 Dec 2026: we don't know who is
viewing, so no "Grandpa Donald" or "Grandma Marian" in story text). The sheet (Family Lore, column F)
was changed first; this applies the same wording to the site files. Safe to run again.
  python3 tools/stories/standalone_13dec.py [--check]
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FIXES = [
    ("His birth certificate is the record that ties Grandpa Donald's father to the Danish Georgesons.",
     "His birth certificate is the record that ties the Waupaca Georgesons to the Danish Georgsen family."),
    ("She became Grandma Marian's grandmother.", "She grew up to be the grandmother of Marian Rosenow."),
]
FILES = ['storymap.html', 'wheel.html', 'discoveries-data.js']
check = '--check' in sys.argv
stale = []
for f in FILES:
    p = os.path.join(ROOT, f)
    s = open(p, encoding='utf-8').read(); n = s
    for a, b in FIXES:
        n = n.replace(a, b)
    if n != s:
        stale.append(f)
        if not check:
            open(p, 'w', encoding='utf-8').write(n)
print(('out of date: ' if check else 'updated: ') + ', '.join(stale) if stale else 'up to date')
sys.exit(1 if check and stale else 0)
