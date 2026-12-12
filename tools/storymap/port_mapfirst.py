"""Bring an archive's StoryMap onto the shared map-first layout (Halley, 12 Dec 2026: "there shouldn't be any
design differences between mine, clint's and the mustermann trees").

Copies the shared layout code from Georgeson's storymap.html (mapfirst, card under/beside the map, short-screen,
Places on the map, the Places button, and the side-panel layout from mapside.py) into another archive. Only the
data differs: the Places list is built here from that archive's own published Calendar events
(calendar-data.js) and the Wheel's place coordinates (wheel.html PLACES); the place's story line comes from the
StoryMap stop at that town. People link to the Wheel only when they are on it and not private.

Usage (from anywhere):  python3 -I port_mapfirst.py <georgeson storymap.html> <target repo dir>
Safe to run twice (each block is replaced).
"""
import json
import re
import sys
from collections import Counter, OrderedDict

GH, REPO = sys.argv[1], sys.argv[2]
gh = open(GH, encoding='utf-8').read()
PATH = REPO + '/storymap.html'
s = open(PATH, encoding='utf-8').read()

def block(src, tag, bid):
    m = re.search(r'<%s id="%s">.*?</%s>' % (tag, bid, tag), src, flags=re.S)
    assert m, bid
    return m.group(0)

# ---------- Places data from this archive ----------
cal = open(REPO + '/calendar-data.js', encoding='utf-8').read()
EV = json.loads(cal[cal.index('['):cal.rindex(']') + 1])
wheel = open(REPO + '/wheel.html', encoding='utf-8').read()
PL = json.loads(re.search(r'const PLACES = (\{.*?\});', wheel, flags=re.S).group(1))
A = json.loads(re.search(r'const ANCESTORS = (\{.*?\});\n', wheel, flags=re.S).group(1))
ONWHEEL = {v['pid'] for v in A.values() if not v.get('private') and v.get('pid')}
ERAS = json.loads('[' + re.search(r'const ALL_ERAS = \[(.*?)\n    \];', s, flags=re.S).group(1).strip().rstrip(',') + ']')
NAMES = {b: m.group(1) for b, m in ((b, re.search(r'"%s": \{.*?"name": "([^"]+?)(?: Branch)?"' % b, s, flags=re.S)) for b in {e['b'] for e in EV}) if m}

norm = lambda t: re.sub(r'[^a-z0-9]+', ' ', t.lower()).strip()
by_name = {}
for pid, v in PL.items():
    try:
        lat, lng = float(v['lat']), float(v['lon'])
    except (KeyError, TypeError, ValueError):
        continue
    by_name.setdefault(norm(v['n']), (pid, v['n'], lat, lng))

def locate(pl):
    """Calendar place -> Wheel place: the longest Wheel name that starts the Calendar name."""
    n = norm(pl)
    if n in by_name:
        return by_name[n]
    best = None
    for k, v in by_name.items():
        if n.startswith(k + ' ') and (best is None or len(k) > len(best[0])):
            best = (k, v)
    return best[1] if best else None

groups = OrderedDict()
missed = Counter()
for e in EV:
    if not e.get('pl'):
        continue
    hit = locate(e['pl'])
    if not hit:
        missed[e['pl']] += 1
        continue
    g = groups.setdefault(hit[0], {'id': hit[0], 'n': e['pl'], 'lat': hit[2], 'lng': hit[3], 'ev': [], 'names': Counter()})
    g['ev'].append(e); g['names'][e['pl']] += 1

def era_text(name, lat, lng):
    for r in ERAS:
        if abs(r.get('lat', 0) - lat) < 0.05 and abs(r.get('lng', 0) - lng) < 0.05:
            return r.get('hook', '')
    first = norm(name.split(',')[0])
    for r in ERAS:
        if norm(r.get('loc', '').split(',')[0]) == first:
            return r.get('hook', '')
    return ''

PH = []
for g in groups.values():
    evs = g['ev']
    name = g['names'].most_common(1)[0][0]
    bc = Counter(e['b'] for e in evs if e.get('b'))
    ppl, seen = [], set()
    for e in evs:
        for nm, wid in e.get('p', []):
            k = wid or nm
            if k in seen:
                continue
            seen.add(k); ppl.append([nm, wid if wid in ONWHEEL else ''])
    ys = [e['y'] for e in evs if e.get('y')]
    PH.append({'id': g['id'], 'n': name, 'lat': g['lat'], 'lng': g['lng'], 'b': bc.most_common(1)[0][0] if bc else '',
               'br': [b for b, _ in bc.most_common()], 'yr': [min(ys), max(ys)] if ys else [],
               't': era_text(name, g['lat'], g['lng']), 'ev': len(evs), 'np': len(ppl), 'ph': 0, 'dc': 0,
               'ppl': ppl[:3], 's': len(evs) + len(ppl)})
PH.sort(key=lambda p: (-p['s'], p['n']))
print('places', len(PH), 'events placed', sum(p['ev'] for p in PH), 'of', sum(1 for e in EV if e.get('pl')),
      '| not on the map:', sum(missed.values()), 'events at', len(missed), 'places', missed.most_common(5))

# ---------- shared code from Georgeson ----------
CSS_HEAD = [block(gh, 'style', b) for b in ('mapfirst-css', 'mockb-css', 'short-screen-css')]
ph_js = block(gh, 'script', 'ph-js')
ph_js = re.sub(r'  const PH = \[.*?\];\n', lambda _: '  const PH = ' + json.dumps(PH, ensure_ascii=False, separators=(',', ':')) + ';\n', ph_js, count=1, flags=re.S)
ph_js = re.sub(r"  const TOP = 5, PAGE = '[^']*';", "  const TOP = 5, PAGE = '';", ph_js)
ph_js = re.sub(r'  const COL = \{.*?\};', '  const COL = {};', ph_js)
ph_js = re.sub(r'  const NAME = \{.*?\};', lambda _: '  const NAME = ' + json.dumps(NAMES, ensure_ascii=False) + ';', ph_js)
links_js = block(gh, 'script', 'places-links-js')
links_js = re.sub(r'const ERA_PLACE = \{.*?\};', 'const ERA_PLACE = {};', links_js, flags=re.S)
BODY = [block(gh, 'script', 'mapfirst-js'), block(gh, 'script', 'mockb-js'), block(gh, 'style', 'ph-css'), ph_js,
        block(gh, 'style', 'places-links-css'), links_js, block(gh, 'style', 'mapside-css'), block(gh, 'script', 'mapside-js')]

ids = re.compile(r'\n?<(style|script) id="(mapfirst-css|mockb-css|short-screen-css|mapfirst-js|mockb-js|ph-css|ph-js|places-links-css|places-links-js|mapside-css|mapside-js)">.*?</\1>', re.S)
s = ids.sub('', s)
anchor = '<style id="focus-room-css">'
assert anchor in s
s = s.replace(anchor, '\n'.join(CSS_HEAD) + '\n' + anchor, 1)
s = s.replace('</body>', '\n'.join(BODY) + '\n</body>', 1)
open(PATH, 'w', encoding='utf-8').write(s)
print('ok', PATH)
