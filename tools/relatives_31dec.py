#!/usr/bin/env python3
"""Aunts and uncles: a card of their own for each brother, sister or child named on a Wheel card who has no slice
(Council 31 Dec 2026, Halley: "Yes, all four").

  tools/relatives_31dec.json   the people (their master-sheet person ID, name and years as on the card, a few plain facts
                               with a source) and the family memories, each credited and taken from a published story.
                               Only people marked died and public go in. "held" = no death record and born after 1916, so
                               possibly living (06, 31 Dec): known here so the check passes, but never written out.
                               They get no card, link or search entry of their own until a death record is found.
  relatives-data.js            written from it: window.FF_RELATIVES, read by wheel-card.js, whole-family.js and site search.

  calendar.html                a name with no slice opens the relative's card. Matched on the calendar's own name (or "cal" in
                               the json, or the name with a year in brackets) AND a year that fits, never on a name alone.
  a memory's "id"              its own address: wheel.html?person=P010&memory=uncle-roy. Never change one: people have the link.

    python3 -I tools/relatives_31dec.py            # from the repo root; safe to run again
    python3 -I tools/relatives_31dec.py --check    # exit 1 if a file is out of date or a card name has no person
    python3 -I tools/relatives_31dec.py --remove walters-granddaughter
                               # takes one person's memories ("from") out for good: this file, the cards, their links and the stamps
Then: node tools/site_search_26dec.js, tools/version_tags.py (last). An archive without the json is left alone.
"""
import glob, json, os, re, sys
CHECK, SRC, OUT = '--check' in sys.argv, 'tools/relatives_31dec.json', 'relatives-data.js'
TAG = '<script id="relatives-31dec" src="relatives-data.js"></script>\n'
if not os.path.isfile(SRC): print('no relatives in this archive'); sys.exit(0)
D, bad = json.load(open(SRC, encoding='utf-8')), []

if '--remove' in sys.argv:
    who = sys.argv[sys.argv.index('--remove') + 1]; n = len(D['memories']); D['memories'] = [m for m in D['memories'] if m.get('from') != who]
    if n == len(D['memories']): sys.exit('no memories from ' + who)
    open(SRC, 'w', encoding='utf-8').write(json.dumps(D, ensure_ascii=False, indent=1)); print('removed', n - len(D['memories']), 'memories from', who)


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
if len({m.get('id') for m in D['memories']}) != len(D['memories']) or not all(re.fullmatch(r'[a-z0-9-]+', m.get('id') or '') for m in D['memories']): bad.append('every memory needs its own id')
for m in D['memories']:
    if m['story'] and m['story'] not in ST: bad.append('no such story: ' + m['story']); continue
    if any(v.get('held') and (k in m['on'] or '{%s:' % k in m['text'] + m['by']) for k, v in D['people'].items()): bad.append('a memory names someone held')
    if not m['story'] and not m.get('from'): bad.append('a memory with no story needs to say who it is from: ' + m['id'])
    mem.append(dict({k: v for k, v in m.items() if k != 'from'}, u='discoveries.html?view=stories&book=%d' % ST[m['story']] if m['story'] else ''))
PEOPLE = {k: v for k, v in D['people'].items() if not v.get('held')}
for k, v in PEOPLE.items():   # fail closed: possibly living (no death year, born after 1916) must be held
    if not v.get('dy') and not re.search(r'\d{4}.\d{4}', v['y']) and int((re.search(r'\d{4}', v.get('by') or v['y']) or [0])[0]) > 1916: bad.append(k + ' may be living: mark held')
# aka is for search only
write(OUT, '/* Written by tools/relatives_31dec.py from tools/relatives_31dec.json. Do not edit by hand. */\nwindow.FF_RELATIVES = '
      + json.dumps({'people': {k: {a: b for a, b in v.items() if a != 'cal'} for k, v in PEOPLE.items()}, 'memories': mem}, ensure_ascii=False, separators=(',', ':')) + ';\n')
RX = re.compile(r'<script id="relatives-31dec" src="relatives-data\.js(?:\?v=\w+)?"></script>\n')
for f in sorted(glob.glob('*.html')):
    t = open(f, encoding='utf-8').read()
    at = '<script id="wheel-card-14dec"' if 'id="wheel-card-14dec"' in t else '<script src="whole-family.js' if '<script src="whole-family.js' in t else None
    if not at or RX.search(t): continue
    write(f, t.replace(at, TAG + at, 1))
# the calendar
c = open('calendar.html', encoding='utf-8').read()
who = {}
for e in grab(c, 'EVENTS') + grab(c, 'UNDATED'):
    for n, pid in e['p']:
        if pid: continue
        m = re.fullmatch(r'(.*?) \((?:b\. )?(\d{4})\)', n)
        for k, v in PEOPLE.items():
            if n not in (v['n'], v.get('cal')) and not (m and m[1] == v['n'] and m[2] == v.get('by')): continue
            b, d = int(v.get('by') or 0), int(v.get('dy') or 0)
            if e['e'] == 'Birth' and e['y'] != b or e['e'] == 'Death' and e['y'] != d or b and e['y'] < b or d and e['y'] > d + 1: continue
            if who.setdefault(n, k) != k: bad.append('two people could be ' + n + ' in the calendar')
        if m is None and who.get(n) is None and any(n == v['n'] for v in PEOPLE.values()): bad.append('a calendar year does not fit ' + n)
new = re.sub(r'const CAL_REL = .*\n', '', c)
new = new.replace('function card(e, full) {', 'const CAL_REL = ' + json.dumps(dict(sorted(who.items())), ensure_ascii=False, separators=(',', ':')) + ';   // written by tools/relatives_31dec.py: relatives with a card of their own\nfunction card(e, full) {', 1)
A1, A2 = "const who = e.p.map((p) => p[1] &&", "const who = e.p.map((p) => [p[0], p[1] || CAL_REL[p[0]]]).map((p) => p[1] &&"
if A2 not in new:
    if new.count(A1) != 1: bad.append('calendar.html: the name line has changed')
    new = new.replace(A1, A2)
write('calendar.html', new)
print('\n'.join(bad) if bad else '%d people, %d held, %d memories, %d calendar names, ok' % (len(PEOPLE), len(D['people']) - len(PEOPLE), len(mem), len(who)))
if '--remove' in sys.argv and not bad:   # new stamps too, or a browser holding the old copy could go on showing them
    import subprocess; subprocess.run([sys.executable, '-I', 'tools/version_tags.py'], check=True)
sys.exit(1 if bad else 0)
