#!/usr/bin/env python3
"""Founder QC item 19 (24 Dec 2026): Recently found cards on the home page are the same height in each row.
Same file in all three archives; edits index.html only. Idempotent; --check exits 1 if anything would change.
Each card fills its grid cell, so a row's cards share top and bottom edges; icon boxes and titles start at the top
with the same padding; all text stays visible. Stacked cards on narrow screens keep their natural height."""
import sys, pathlib
MARK = '/* RECENT-CARDS-24DEC */'
CSS = MARK + """
.fa .fa-new-list > li { display: flex; min-width: 0; }
.fa .fa-new-list > li > a { flex: 1 1 auto; align-items: flex-start; padding: 8px 10px 8px 8px; }
.fa .fa-new-list .fa-nt { padding-top: 2px; }
.fa .fa-new-list .fa-nt small { margin-top: 2px; }
"""
def main():
    p = pathlib.Path(__file__).resolve().parent.parent / 'index.html'; s = p.read_text(encoding='utf-8'); o = s
    if MARK not in s:
        assert '.fa-new-list a {' in s, 'index.html has no Recently found cards'
        i = s.rfind('</style>', 0, s.find('</head>')); s = s[:i] + CSS + s[i:]
    if s != o:
        if '--check' in sys.argv: print('would change index.html'); sys.exit(1)
        p.write_text(s, encoding='utf-8'); print('patched index.html')
    else: print('index.html already up to date')
if __name__ == '__main__': main()
