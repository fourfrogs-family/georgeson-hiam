#!/usr/bin/env python3
"""Calendar: a date is shown only as exactly as the record gives it. Same file in all three archives.

  python3 tools/calendar_precision_31dec.py          apply
  python3 tools/calendar_precision_31dec.py --check  exit 1 if anything is out of date

tools/calendar_precision_31dec.json lists, from the master sheet's Events tab (31 Dec 2026):
  words   rows whose year is about / before / after: the row carries c, shown as "About 1467"
  tree    rows whose only source is a family tree: they say so, like the dated ones already did
  edit    rows whose day, source label or note was wrong ("to": new values; a row that loses its day stays in Year by year)
Places in England say England, as every other page already does (the United Kingdom dates from 1801).
Run before tools/version_tags.py.
"""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(ROOT, 'tools/calendar_precision_31dec.json'), encoding='utf-8'))
TREE = 'From a family tree, no other sources'
CODE = [
    ("const when = full ? [e.d ? e.d : '', e.m ? MN[e.m - 1] : '', e.y].filter(Boolean).join(' ') : e.y;", "const when = full ? [e.c || '', e.d ? e.d : '', e.m ? MN[e.m - 1] : '', e.y].filter(Boolean).join(' ') : e.y;", 1),   # c: "About", "Before", "After"
    ("<span class=\"y\">${e.y !== prev ? e.y : ''}</span>", "<span class=\"y\">${e.c ? e.c + '<br>' + e.y : e.y !== prev ? e.y : ''}</span>", 1),
    ("prev = e.y; return r;", "prev = e.c ? null : e.y; return r;", 3),
]
NI = 'Northern Ireland, United Kingdom'
def place(p):
    if not p or not p.endswith('United Kingdom'): return p
    if p == NI: return 'Ulster, Ireland'
    if p.startswith('England,'): return 'England'
    if re.search(r'Scotland|Wales|Glamorgan', p) or p in D.get('keepUK', []): return p
    return re.sub(r'United Kingdom$', 'England', p)
def same(e, r): return e['e'] in (r['e'], r.get('to', {}).get('e')) and e['y'] == r['y'] and e['p'][0][0] == r['n'] and (len(e['p']) > 1) == ('n2' in r)
used = set()
def fix(e):
    e = dict(e)
    if e.get('pl'): e['pl'] = place(e['pl'])
    for k in ('edit', 'words', 'tree'):
        for i, r in enumerate(D[k]):
            if not same(e, r): continue
            used.add((k, i))
            if k == 'edit': e.update(r['to'])
            elif k == 'words': e['c'] = r['c']
            elif not e.get('q'): e['q'] = TREE
    return e
def rows(s, name, arr):
    m = re.search(name + r' ?= ?', s); a = m.end(); v, n = json.JSONDecoder().raw_decode(s[a:]); return a, n, v
J = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':'))
out = {}
s = open(os.path.join(ROOT, 'calendar.html'), encoding='utf-8').read()
a, n, ev = rows(s, 'const EVENTS', 1); ev = [fix(e) for e in ev]
keep = [e for e in ev if e.get('d')]; lost = [e for e in ev if not e.get('d')]
s = s[:a] + J(keep) + s[a + n:]
a, n, un = rows(s, 'const UNDATED', 1); un = [fix(e) for e in un]
s = s[:a] + J(sorted(un + lost, key=lambda e: (e['y'] or 9999)) if lost else un) + s[a + n:]
m = re.search(r'const CAL_PLACE_IDS = /\*PLACE-IDS\*/', s); v, n = json.JSONDecoder().raw_decode(s[m.end():])
s = s[:m.end()] + J({place(k): x for k, x in v.items()}) + s[m.end() + n:]
for x, y, c in CODE:
    if s.count(y) == c: continue
    assert s.count(x) == c, (x, s.count(x)); s = s.replace(x, y)
out['calendar.html'] = s
s = open(os.path.join(ROOT, 'calendar-data.js'), encoding='utf-8').read()
a, n, fe = rows(s, r'window\.FAMILY_EVENTS', 1); fe = [fix(e) for e in fe]
out['calendar-data.js'] = s[:a] + J(fe) + s[a + n:]
for k in ('edit', 'words', 'tree'):
    for i, r in enumerate(D[k]): assert (k, i) in used, ('no such row', k, r)
stale = [p for p, t in out.items() if t != open(os.path.join(ROOT, p), encoding='utf-8').read()]
if '--check' in sys.argv:
    print('out of date: ' + ', '.join(stale) if stale else 'calendar precision up to date'); sys.exit(bool(stale))
for p in stale: open(os.path.join(ROOT, p), 'w', encoding='utf-8').write(out[p])
print('wrote', stale)
