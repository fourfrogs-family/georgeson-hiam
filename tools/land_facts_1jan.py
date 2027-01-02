#!/usr/bin/env python3
"""The same facts on every journey over land: who travelled, how they went, how long or how far, why (1 Jan 2027).

    python3 -I tools/land_facts_1jan.py [--check]

Halley, 1 Jan 2027: the facts on an ocean crossing "should be standard for every interesting crossing, atlantic or not".
Reads tools/land_facts.json ({page: {move id: [[label, words, link?]]}}) and puts the facts into each page's own data,
shown by the page's story card. What was usual then always starts with "At the time:". A move over the ocean links to its
page under Across the ocean instead. The page itself is drawn by land-page.js (tools/land_page_2jan.py, 2 Jan 2027).
Run tools/map_layers_14dec.js and the version tags after it. --check: exit 1 if a page would change.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = 'window.HISTORIC = '
stale = []
for page, moves in json.loads((ROOT / 'tools/land_facts.json').read_text('utf-8')).items():
    f = ROOT / (page + '.html')
    was = s = f.read_text('utf-8')
    i = s.index(DATA) + len(DATA)
    d, n = json.JSONDecoder().raw_decode(s[i:])
    if {m['id'] for m in d['moves']} != set(moves):
        sys.exit(page + ': the moves on the page and in tools/land_facts.json differ')
    for m in d['moves']:
        m['facts'] = moves[m['id']]
    s = s[:i] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + s[i + n:]
    if s != was:
        stale.append(page)
        if '--check' not in sys.argv:
            f.write_text(s, 'utf-8')
print('land facts:', ('would change ' if '--check' in sys.argv else 'changed ') + ', '.join(stale) if stale else 'up to date')
sys.exit(1 if stale and '--check' in sys.argv else 0)
