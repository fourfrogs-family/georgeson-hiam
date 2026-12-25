#!/usr/bin/env python3
"""PLACE-HOLD-25DEC: pictures held off the public place listings.

A picture whose Images row says Map_Status "Hold-Exclude" never shows on places.html (or its trial copy),
and a place that only existed for that picture is dropped with it: from the Places list, the StoryMap place
index and the Discoveries place-name list. Invitation-only Wheel share pages are not touched.

  python3 tools/place_hold_25dec.py          apply
  python3 tools/place_hold_25dec.py --check  fail if a held picture, or a place left empty by one, is still served
Re-run after tools/build_places.py, story_people.py or any StoryMap rebuild, then linker, version_tags.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HELD = ['img-ehwi5xx9gu.jpg']   # Images row 486, Map_Status Hold-Exclude (Research Desk, 25 Dec)
CHECK = '--check' in sys.argv
dec = json.JSONDecoder()


def read(f):
    return open(os.path.join(ROOT, f), encoding='utf-8').read()


def places_obj(s):
    m = re.search(r'const PLACES = ', s)
    if not m: return None, None, None
    obj, end = dec.raw_decode(s, m.end())
    return obj, m.end(), end


emptied, out = set(), {}
for f in ('places.html', 'places-trial.html'):
    if not os.path.exists(os.path.join(ROOT, f)): continue
    s0 = s = read(f)
    obj, a, z = places_obj(s)
    if obj is None: continue
    for k, p in list(obj.items()):
        docs = [d for d in p.get('docs', []) if d.get('f') not in HELD]
        if len(docs) == len(p.get('docs', [])): continue
        p['docs'] = docs
        if not docs and not p.get('ev') and not p.get('eras') and not p.get('from') and not p.get('to'):
            del obj[k]; emptied.add(k)
    if emptied or s[a:z] != json.dumps(obj, ensure_ascii=False, separators=(',', ':')):
        s = s[:a] + json.dumps(obj, ensure_ascii=False, separators=(',', ':')) + s[z:]
    for k in emptied:   # the place-name lookup beside PLACES
        s = re.sub(r',"%s":"[^"]*"|"%s":"[^"]*",' % (k, k), '', s)
    out[f] = (s0, s)
gone = emptied | {k for k in ['SIREN_WI'] if k not in read('places.html')}   # stays dropped after a re-run
for f in ('storymap.html', 'storymap-trial-cardbelow.html', 'storymap-trial-mapfirst.html', 'discoveries.html'):
    if not os.path.exists(os.path.join(ROOT, f)): continue
    s0 = s = out.get(f, (read(f),))[0]
    for k in gone:
        # StoryMap place index: only a place with nothing but the held picture (dc 1, no events, people or photos)
        s = re.sub(r',\{"id":"%s","n":"[^"]*","lat":[-\d.]+,"lng":[-\d.]+,"b":"","br":\[\],"yr":\[\d+,\d+\],"t":"","ev":0,"np":0,"ph":0,"dc":1,"ppl":\[\],"s":0\}' % k, '', s)
        s = re.sub(r',\["[^"\]]*","%s",\[\]\]' % k, '', s)   # Discoveries place-name list
    out[f] = (s0, s)
bad = [f for f, (a, b) in out.items() if a != b]
for f in bad:
    if not CHECK: open(os.path.join(ROOT, f), 'w', encoding='utf-8').write(out[f][1])
held_left = [f for f in ('places.html', 'places-trial.html') if os.path.exists(os.path.join(ROOT, f)) and any(h in (out.get(f, (None, read(f)))[1]) for h in HELD)]
print('place_hold_25dec:', ('would change ' if CHECK else 'changed ') + ', '.join(bad) if bad else 'up to date', ('| held still in ' + ', '.join(held_left)) if held_left else '')
sys.exit(1 if CHECK and (bad or held_left) else 0)
