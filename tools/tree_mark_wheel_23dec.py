#!/usr/bin/env python3
"""TREE-MARK-WHEEL-23DEC: the Wheel card for Katherine Helwig shows her 1850 birth with the same cue the Calendar and
Places use for that tree-only event ("from a family tree, unsourced"; Halley's card 23 Dec 2026, "Keep public, marked
family tree"; 06 L-tm-a). Only the card's life line changes; the birth year itself is untouched.
Idempotent: python3 tools/tree_mark_wheel_23dec.py [--check]"""
import os, re, sys

CHECK = '--check' in sys.argv
MARK = 'from a family tree, unsourced'
OLD = re.compile(r'("lifespan":\s*")b\. 1850(")')
NEW = r'\g<1>b. 1850 · ' + MARK + r'\g<2>'
changed = []
for f in sorted(x for x in os.listdir('.') if re.fullmatch(r'wheel(-[\w-]+)?\.html', x)):
    s = open(f, encoding='utf-8').read()
    # pages write the data compact or spaced; every page that holds P101 must be found
    m = re.search(r'"pid":\s*"P101",\s*"private":\s*false,\s*"name":\s*"Katherine Helwig"[^{}]*', s)
    if not m:
        if '"P101"' in s: sys.exit(f + ': holds P101 but its entry was not found; edit by hand')
        continue
    seg = m.group(0)
    if ('b. 1850 · ' + MARK) in seg: continue
    if len(OLD.findall(seg)) != 1: sys.exit(f + ': P101 life line not as expected; edit by hand')
    changed.append(f)
    if not CHECK: open(f, 'w', encoding='utf-8').write(s[:m.start()] + OLD.sub(NEW, seg) + s[m.end():])
print(('would change: ' if CHECK else 'changed: ') + (', '.join(changed) or 'nothing'))
sys.exit(1 if CHECK and changed else 0)
