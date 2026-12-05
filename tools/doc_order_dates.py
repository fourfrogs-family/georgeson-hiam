#!/usr/bin/env python3
"""Wheel card pictures: sort by the real date, not by the first number in it.

The old order key was parseInt(im.year), so "14 Jul 1870" sorted as the year 14
and every day-first date jumped ahead of the year-only ones. The new key takes
the four-digit year, then the month and day when they are there (so 1845 sorts
before "16 Jul 1850", and two records in one year keep their month order).
Undated pictures still use the educated guess (gy), never shown (doc_order.py).
Run from the repo root: python3 tools/doc_order_dates.py [page ...]
Idempotent.
"""
import sys

OLD = ("const yr = (im) => { const y = parseInt(im.year, 10); "
       "return Number.isFinite(y) ? y : im.gy || 99999; };")
NEW = ("const yr = (im) => { const s = String(im.year || ''); "
       "const y = s.match(/(?<!\\d)(\\d{4})(?!\\d)/); if (!y) return im.gy || 99999; "
       "const mo = s.match(/\\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)/i); "
       "const d = s.match(/^\\s*(\\d{1,2})\\s+[A-Za-z]/); "
       "const m = mo ? 'janfebmaraprmayjunjulaugsepoctnovdec'.indexOf(mo[1].toLowerCase()) / 3 + 1 : 0; "
       "return +y[1] + (m * 32 + (d ? +d[1] : 0)) / 1000; };  // doc_order_dates.py")

pages = sys.argv[1:] or ['wheel.html']
for p in pages:
    h = open(p, encoding='utf-8').read()
    if NEW in h:
        print(p, 'already done'); continue
    n = h.count(OLD)
    if n != 1:
        sys.exit(f'{p}: expected the old order line once, found {n}')
    open(p, 'w', encoding='utf-8').write(h.replace(OLD, NEW))
    print(p, 'fixed')
