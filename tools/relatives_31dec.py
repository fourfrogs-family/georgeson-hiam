#!/usr/bin/env python3
"""Aunts and uncles: a card of their own for each brother, sister or child named on a Wheel card who has no slice
(Council 31 Dec 2026, Halley: "Yes, all four").

  tools/relatives_31dec.json   the people (their master-sheet person ID, name and years as on the card, a few plain facts
                               with a source) and the family memories, each credited and taken from a published story.
                               Only people marked died and public go in. "quiet" = no death record and born after 1916:
                               name and years only.
  relatives-data.js            written from it: window.FF_RELATIVES, read by wheel-card.js, whole-family.js and site search.

    python3 -I tools/relatives_31dec.py            # from the repo root; safe to run again
    python3 -I tools/relatives_31dec.py --check    # exit 1 if a file is out of date or a card name has no person
Then: node tools/site_search_26dec.js, tools/version_tags.py (last). An archive without the json is left alone.
"""
import glob, json, os, re, sys
CHECK, SRC, OUT = '--check' in sys.argv, 'tools/relatives_31dec.json', 'relatives-data.js'
TAG = '<script id="relatives-31dec" src="relatives-data.js"></script>\n'
if not os.path.isfile(SRC): print('no relatives in this archive'); sys.exit(0)
D, bad = json.load(open(SRC, encoding='utf-8')), []


def grab(t, name):
    m = re.search(r'const ' + name + r' = ', t)
    return json.JSONDecoder().raw_decode(t[m.end():])[0] if m else None


def js(f, name):
    t = open(f, encoding='utf-8').read(); m = re.search(r'window\.' + name + r'\s*=\s*', t)
    return json.JSONDecoder().raw_decode(t[m.end():])[0]


def write(f, t):
    if os.path.isfile(f) and open(f, encoding='utf-8').read() == t: return
    if CHECK: bad.append(f + ' is out of date')
    else: open(f, 'w', encoding='utf-8').write(t); print('written', f)


# every relative named on a card is one known person, and nobody with a slice is in the list
w = open('wheel.html', encoding='utf-8').read(); A, F = grab(w, 'ANCESTORS'), grab(w, 'FAMILY')
slices = {p.get('pid') for p in A.values()}
have = {(p['n'], p['y']): k for k, p in D['people'].items()}
if len(have) != len(D['people']): bad.append('two people share a name and years')
for k in D['people']:
    if k in slices: bad.append(k + ' has a slice')
for k, v in F.items():
    if (A.get(k) or {}).get('private'): continue
    for e in [e for g in 'shk' for e in v.get(g, [])]:
        if not e.get('a') and e['n'] != 'Private' and (e['n'], e.get('y', '')) not in have: bad.append('a card names someone the list lacks: slot ' + k)
# a memory points at its story by title, so a moved book number never breaks it
ST = {s['t']: i for i, s in enumerate(js('discoveries-data.js', 'DISCOVERY_STORIES')) if s and not s.get('off') and not s.get('privacyHold')}
mem = []
for m in D['memories']:
    if m['story'] not in ST: bad.append('no such story: ' + m['story']); continue
    if any(D['people'].get(k, {}).get('quiet') for k in m['on']): bad.append('a memory sits on a quiet card')
    mem.append(dict(m, u='discoveries.html?view=stories&book=%d' % ST[m['story']]))
# aka is for search only
write(OUT, '/* Written by tools/relatives_31dec.py from tools/relatives_31dec.json. Do not edit by hand. */\nwindow.FF_RELATIVES = '
      + json.dumps({'people': D['people'], 'memories': mem}, ensure_ascii=False, separators=(',', ':')) + ';\n')
RX = re.compile(r'<script id="relatives-31dec" src="relatives-data\.js(?:\?v=\w+)?"></script>\n')
for f in sorted(glob.glob('*.html')):
    t = open(f, encoding='utf-8').read()
    at = '<script id="wheel-card-14dec"' if 'id="wheel-card-14dec"' in t else '<script src="whole-family.js' if '<script src="whole-family.js' in t else None
    if not at or RX.search(t): continue
    write(f, t.replace(at, TAG + at, 1))
print('\n'.join(bad) if bad else '%d people, %d memories, ok' % (len(D['people']), len(mem)))
sys.exit(1 if bad else 0)
