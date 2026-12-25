#!/usr/bin/env python3
"""TREE-MARKS-23DEC: five Volga events whose only source is a family tree (sheet Events WZS-E020, WZS-E021, WZS-E026,
WZS-E027 and E205, Proof "Tree-only") stay public, marked as from a family tree (Halley's card, 23 Dec 2026:
"Keep public, marked family tree"). The Calendar shows the mark it already uses ("from a family tree, unsourced");
the Places timelines show the same words in the event's note line. Idempotent: python3 tools/tree_marks_23dec.py [--check]"""
import json, os, sys

ROOT = os.getcwd()
CHECK = '--check' in sys.argv
MARK = 'from a family tree, unsourced'
# (year, event, person as the pages name them)
EVENTS = [(1770, 'Birth', 'Maria B. Zimmerman'), (1851, 'Death', 'Maria B. Zimmerman'),
          (1800, 'Birth', 'Anna L. H. Moor'), (1872, 'Death', 'Anna L. H. Moor'), (1850, 'Birth', 'Katherine Helwig')]
changed = []


def mark(f, start, key):
    s = open(os.path.join(ROOT, f), encoding='utf-8').read()
    i = s.index(start); j = s.index('[', i)
    v, end = json.JSONDecoder().raw_decode(s, j)
    n = 0
    for e in v:
        if any(e.get('y') == y and e.get('e') == ev and e.get('p') and e['p'][0][0] == who for y, ev, who in EVENTS):
            n += 1
            if e.get(key) != MARK: e[key] = MARK
    if n != len(EVENTS): sys.exit('%s: found %d of %d events' % (f, n, len(EVENTS)))
    new = s[:j] + json.dumps(v, ensure_ascii=False, separators=(',', ':')) + s[end:]
    if json.dumps(json.JSONDecoder().raw_decode(s, j)[0], ensure_ascii=False, separators=(',', ':')) != s[j:end]:
        sys.exit(f + ': list does not round-trip; edit by hand')
    if new != s:
        changed.append(f)
        if not CHECK: open(os.path.join(ROOT, f), 'w', encoding='utf-8').write(new)


mark('calendar.html', 'const UNDATED = ', 'q')
s = open(os.path.join(ROOT, 'places.html'), encoding='utf-8').read()
# places.html keeps one event list per place; mark every matching event wherever it sits
out, pos, hits = [], 0, 0
dec = json.JSONDecoder()
import re
for m in re.finditer(r'\{"y":(\d+),"m":0,"d":0,"e":"(\w+)","p":\[\["([^"]+)",""\]\]|\{"y":(\d+),"m":0,"d":0,"e":"(\w+)","p":\[\["(Katherine Helwig)","P101"\]\]', s):
    y, ev, who = (int(m.group(1)), m.group(2), m.group(3)) if m.group(1) else (int(m.group(4)), m.group(5), m.group(6))
    if (y, ev, who) not in EVENTS: continue
    o, end = dec.raw_decode(s, m.start())
    if json.dumps(o, ensure_ascii=False, separators=(',', ':')) != s[m.start():end]: sys.exit('places.html: does not round-trip')
    hits += 1
    if o.get('n') != MARK:
        o['n'] = MARK
        out.append((m.start(), end, json.dumps(o, ensure_ascii=False, separators=(',', ':'))))
if hits < len(EVENTS): sys.exit('places.html: found %d events' % hits)
for a, b, t in reversed(out):
    s = s[:a] + t + s[b:]
if out:
    changed.append('places.html')
    if not CHECK: open(os.path.join(ROOT, 'places.html'), 'w', encoding='utf-8').write(s)
print(('would change: ' if CHECK else 'changed: ') + (', '.join(changed) or 'nothing (unchanged)'))
