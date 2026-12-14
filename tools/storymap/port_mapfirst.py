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

def close(r, lat, lng, km=75):
    """A StoryMap stop and a Wheel place share a town only when they are within km of each other
    (Halley, 13 Dec 2026: places that share a name are told apart by evidence, never by the name)."""
    import math
    try:
        a, b = math.radians(float(r.get('lat'))), math.radians(lat)
        d = math.radians(lng - float(r.get('lng')))
    except (TypeError, ValueError):
        return False
    return 6371 * math.acos(min(1, math.sin(a) * math.sin(b) + math.cos(a) * math.cos(b) * math.cos(d))) <= km


def era_text(name, lat, lng):
    for r in ERAS:
        if abs(r.get('lat', 0) - lat) < 0.05 and abs(r.get('lng', 0) - lng) < 0.05:
            return r.get('hook', '')
    first = norm(name.split(',')[0])
    for r in ERAS:   # same town name AND close by: a name alone is not enough (Fairfield, CT is not Fairfield, WA)
        if norm(r.get('loc', '').split(',')[0]) == first and close(r, lat, lng):
            return r.get('hook', '')
    return ''

SAY = {
    'Birth': '{w} was born', 'Baptism': '{w} was baptized', 'Christening': '{w} was baptized',
    'Marriage': '{w} married', 'Engagement': '{w} were engaged', 'Death': '{w} died', 'Burial': '{w} was buried',
    'Cremation': '{w} was cremated', 'Emigration': '{w} came to America', 'Immigration': '{w} arrived in America',
    'Naturalization': '{w} became a U.S. citizen', 'Declaration of intention': '{w} took the first step toward citizenship',
    'Confirmation': '{w} was confirmed', 'Divorce': '{w} divorced', 'Census': '{w} appeared in the census',
    'Residence': '{w} lived here', 'Military': '{w} served in the military', 'Land': '{w} got land here',
}   # the same words as Georgeson's tools/build_places.py
BMETA = {}
for b in [k for k in re.findall(r'\n  "([a-z]+)": \{\n    "id"', s) if k in {e['b'] for e in EV if e.get('b')}]:
    m = re.search(r'"%s": \{.*?"name": "([^"]+?)(?: Branch)?",.*?"color": "(#[0-9A-Fa-f]{6})"' % b, s, flags=re.S)
    if m: BMETA[b] = [m.group(1), m.group(2)]

def era_rows(lat, lng, name):
    out = []
    first = norm(name.split(',')[0])
    for i, r in enumerate(ERAS):
        near = abs(r.get('lat', 0) - lat) < 0.05 and abs(r.get('lng', 0) - lng) < 0.05
        if near or (norm(r.get('loc', '').split(',')[0]) == first and close(r, lat, lng)):
            out.append((i, {'y': r.get('era', ''), 't': r.get('hook', ''), 'b': r.get('branch', ''), 's': r.get('s', 0) or 0}))
    return out

PLACES, ERA_PLACE = {}, {}
for g in groups.values():
    evs = sorted(g['ev'], key=lambda e: (e.get('y') or 0, e.get('m') or 0, e.get('d') or 0))
    name = g['names'].most_common(1)[0][0]
    er = era_rows(g['lat'], g['lng'], name)
    for i, _ in er:
        ERA_PLACE.setdefault(str(i), [g['id'], name.split(',')[0]])
    eras = sorted([x for _, x in er], key=lambda x: x['s'])
    lines = [{'y': e['y'], 'm': e.get('m') or 0, 'd': e.get('d') or 0, 'e': e['e'],
              'p': [[nm, wid if wid in ONWHEEL else ''] for nm, wid in e.get('p', [])], 'b': e.get('b', ''),
              'k': SAY.get(e['e'], '{w}: ' + e['e'].lower())} for e in evs if e.get('y')]
    brs = sorted({x['b'] for x in lines + eras if x['b'] in BMETA})
    ys = [x['y'] for x in lines] + [x['s'] for x in eras if x['s']]
    PLACES[g['id']] = {'n': name, 'a': '', 'lat': str(g['lat']), 'lng': str(g['lng']), 'br': brs, 'yr': [min(ys), max(ys)] if ys else [],
                       'ev': lines, 'docs': [], 'eras': eras, 'from': [], 'to': []}

PH = []
for pid, p in PLACES.items():
    ppl, seen = [], set()
    for e in p['ev']:
        for nm, wid in e['p']:
            k = wid or nm
            if k in seen: continue
            seen.add(k); ppl.append([nm, wid])
    bc = Counter(e['b'] for e in p['ev'] if e['b'])
    PH.append({'id': pid, 'n': p['n'], 'lat': float(p['lat']), 'lng': float(p['lng']), 'b': bc.most_common(1)[0][0] if bc else (p['br'] or [''])[0],
               'br': [b for b, _ in bc.most_common()] or p['br'], 'yr': p['yr'], 't': (p['eras'][0]['t'] if p['eras'] else ''),
               'ev': len(p['ev']), 'np': len(ppl), 'ph': 0, 'dc': 0, 'ppl': ppl[:3], 's': len(p['ev']) + len(ppl)})
PH.sort(key=lambda p: (-p['s'], p['n']))
print('places', len(PH), 'events placed', sum(p['ev'] for p in PH), 'of', sum(1 for e in EV if e.get('pl')),
      '| not on the map:', sum(missed.values()), 'events at', len(missed), 'places', missed.most_common(5), '| stops linked', len(ERA_PLACE), 'of', len(ERAS))

# people for the Places search: only people on the Wheel, not private, and known to have died (a living person never
# gets a list of the towns in their life: privacy §7, the same rule as Georgeson's build_places.py)
in_place = {}
for pid, p in PLACES.items():
    for e in p['ev']:
        for nm, w in e['p']:
            if w: in_place.setdefault(w, []).append((e['y'], pid))
PEOPLE = []
for v in sorted(A.values(), key=lambda v: int(v.get('ahn') or 0)):
    if v.get('private') or v.get('pid') not in ONWHEEL: continue
    if not (v.get('deathDate') or re.search(r'\d{3,4}\s*[–-]\s*\d{3,4}', v.get('lifespan') or '')): continue
    order = []
    for _, pid in sorted(in_place.get(v['pid'], [])):
        if pid not in order: order.append(pid)
    if not order: continue
    hay = ' '.join(str(v.get(k) or '') for k in ('name', 'surname', 'otherNames', 'birthPlace', 'deathPlace', 'country', 'countryDisplay', 'lifespan', 'given'))
    br = (v.get('branch') or '').split(' ')[0].lower()
    PEOPLE.append({'id': v['pid'], 'n': v['name'], 'l': v.get('lifespan', ''), 'c': v.get('country', '') if v.get('country') != 'Unknown' else '',
                   'b': br if br in BMETA else '', 'h': hay, 'pl': order})
print('people in the Places search', len(PEOPLE))

# ---------- places.html: this archive's own head and header, Georgeson's Places page code ----------
gp = open(GH.rsplit('/', 1)[0] + '/places.html', encoding='utf-8').read()
cal = open(REPO + '/calendar.html', encoding='utf-8').read()
head = cal[:cal.index('</head>')]
head = re.sub(r'<title>(.*?)Family Calendar</title>', r'<title>\1Places</title>', head)
head = re.sub(r'(<meta property="og:title" content="[^"]*?)Family Calendar"', r'\1Places"', head)
head = head.replace('/calendar.html"', '/places.html"')
head = re.sub(r'\n?<style id="(views-repass-8dec|ystrip-am-css|monthhead-wrap-css)">.*?</style>', '', head, flags=re.S)
gstart = gp.index('<link rel="stylesheet" href="vendor/leaflet/leaflet.css" />')
head += gp[gstart:gp.index('</style>', gp.index('<style id="places-css">')) + 8] + '\n'
fr = gp.index('<style id="focus-room-css">'); head += gp[fr:gp.index('</style>', fr) + 8] + '\n' if '<style id="focus-room-css">' not in head else ''
b0 = cal.index('<body'); hdr = cal[b0:cal.index('</header>', b0) + 9]
hdr = hdr.replace('<span class="site-tab is-current" aria-current="page">Calendar</span>', '<a href="calendar.html" class="site-tab">Calendar</a>')
hdr = hdr.replace('<a href="storymap.html" class="site-tab"><span class="ff-lg">Map of moves', '<a href="storymap.html" class="site-tab is-current" aria-current="page"><span class="ff-lg">Map of moves', 1)
assert hdr.count('is-current') == 1, 'calendar header changed; check the template'
rest = gp[gp.index('</header>', gp.index('<body')) + 9:]
J = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':'))
rest = re.sub(r'const PLACES = \{.*?\};\n', lambda _: 'const PLACES = ' + J(PLACES) + ';\n', rest, count=1, flags=re.S)
rest = re.sub(r'const NAMES = \{.*?\};\n', lambda _: 'const NAMES = ' + J({k: v['n'] for k, v in PLACES.items()}) + ';\n', rest, count=1, flags=re.S)
rest = re.sub(r'const PEOPLE = \[.*?\];\n', lambda _: 'const PEOPLE = ' + J(PEOPLE) + ';\n', rest, count=1, flags=re.S)
rest = re.sub(r'const BR = \{.*?\};\n', lambda _: 'const BR = ' + J(BMETA) + ';\n', rest, count=1, flags=re.S)
for k in ('PLACES', 'NAMES', 'PEOPLE', 'BR'):
    assert ('const %s = ' % k) in rest
page = head + '</head>\n' + hdr + rest
open(REPO + '/places.html', 'w', encoding='utf-8').write(page)
print('wrote', REPO + '/places.html', len(page), 'bytes')

# ---------- shared code from Georgeson ----------
CSS_HEAD = [block(gh, 'style', b) for b in ('mapfirst-css', 'mockb-css', 'short-screen-css')]
ph_js = block(gh, 'script', 'ph-js')
ph_js = re.sub(r'  const PH = \[.*?\];\n', lambda _: '  const PH = ' + json.dumps(PH, ensure_ascii=False, separators=(',', ':')) + ';\n', ph_js, count=1, flags=re.S)
ph_js = re.sub(r"  const TOP = 5, PAGE = '[^']*';", "  const TOP = 5, PAGE = 'places.html';", ph_js)
ph_js = re.sub(r'  const COL = \{.*?\};', '  const COL = {};', ph_js)
ph_js = re.sub(r'  const NAME = \{.*?\};', lambda _: '  const NAME = ' + json.dumps(NAMES, ensure_ascii=False) + ';', ph_js)
links_js = block(gh, 'script', 'places-links-js')
links_js = re.sub(r'const ERA_PLACE = \{.*?\};', lambda _: 'const ERA_PLACE = ' + json.dumps(ERA_PLACE, ensure_ascii=False) + ';', links_js, flags=re.S)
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
