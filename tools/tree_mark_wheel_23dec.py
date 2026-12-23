#!/usr/bin/env python3
"""TREE-MARK-WHEEL-23DEC: the Wheel card for Katherine Helwig shows her 1850 birth with the same cue the Calendar and
Places use for that tree-only event ("from a family tree, unsourced"; Halley's card 23 Dec 2026, "Keep public, marked
family tree"; 06 L-tm-a). Only the card's life line changes; the birth year itself is untouched.
Idempotent: python3 tools/tree_mark_wheel_23dec.py [--check]"""
import os, re, sys

CHECK = '--check' in sys.argv
MARK = 'from a family tree, unsourced'
OLD, NEW = '"lifespan":"b. 1850"', '"lifespan":"b. 1850 · ' + MARK + '"'
changed = []
for f in sorted(x for x in os.listdir('.') if re.fullmatch(r'wheel(-[\w-]+)?\.html', x)):
    s = open(f, encoding='utf-8').read()
    m = re.search(r'"pid":"P101","private":false,"name":"Katherine Helwig"[^{}]*', s)
    if not m: continue
    seg = m.group(0)
    if NEW in seg: continue
    if seg.count(OLD) != 1: sys.exit(f + ': P101 life line not as expected; edit by hand')
    changed.append(f)
    if not CHECK: open(f, 'w', encoding='utf-8').write(s[:m.start()] + seg.replace(OLD, NEW) + s[m.end():])
print(('would change: ' if CHECK else 'changed: ') + (', '.join(changed) or 'nothing'))
sys.exit(1 if CHECK and changed else 0)
