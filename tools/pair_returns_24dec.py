#!/usr/bin/env python3
"""Pair returns 24 Dec 2026 (Desk-verified G batch, desk-verdicts-G-24dec-v1): Images N22/S22 and N445/S445, and the
"How many children did Kirsten Georgeson have?" mystery note. Plain text swaps across the site; idempotent; --check."""
import glob, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
SWAPS = [
  ("Agnes Lee died in May 1960 at the Johnson Hospital in Lanesboro, Minnesota, aged 89. Born Agnes Moldrem in Norway in 1870, she came to America at five and spent her last years with her daughter in Peterson.",
   "Agnes Lee lived with her daughter in Peterson. She died at Johnson Hospital in Lanesboro, Minnesota, aged 89."),
  ("Agnes Lee, from a fjord village to a Minnesota farm", "Agnes Lee of Peterson"),
  ("of the Town of Waupaca, reporting 11 of Kate's children living and two who had died.",
   "of the Town of Waupaca. Counting as of her 1895 birth, he reported 11 of Kate's children living and two who had died."),
  ("counted as of Cassie&#x27;s birth in 1895, as the form directs.<span class=\"rec-", "counted as of Cassie&#x27;s birth in 1895, as the form directs: 13 births by 1895.<span class=\"rec-"),
  ("counted as of Cassie's birth in 1895, as the form directs.\"", "counted as of Cassie's birth in 1895, as the form directs: 13 births by 1895.\""),
]
files = sorted(set(glob.glob(str(ROOT / '*.html')) + glob.glob(str(ROOT / '*.js')) + glob.glob(str(ROOT / 'x-*/*.js')) + [str(ROOT / 'tools/papers_text.json')]))
changed = []
for f in files:
    p = pathlib.Path(f); s = p.read_text(encoding='utf-8'); o = s
    for a, b in SWAPS:
        if b not in s: s = s.replace(a, b)
    if s != o: changed.append(p.name); (None if '--check' in sys.argv else p.write_text(s, encoding='utf-8'))
print('\n'.join(changed) or 'nothing to change')
if '--check' in sys.argv and changed: sys.exit(1)
