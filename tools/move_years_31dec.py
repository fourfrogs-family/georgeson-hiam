#!/usr/bin/env python3
"""Moves and homes on the Timeline say only what the records say. Same file in georgeson-hiam and harris-ledford-archive.

  python3 tools/move_years_31dec.py          apply
  python3 tools/move_years_31dec.py --check  exit 1 if anything is out of date

The rows live in tools/move_years_31dec.json, read against the master sheet's Migrations and Events tabs on 31 Dec 2026.
A move needs someone recorded living there (a census, a deed, a draft card, a dated letter) or a family account of the journey.
A birth, a wedding or a death in a new place is not a move: it stays on the Calendar, and the place stays on the map.

moves:  y    year the map draws the move at (only where the old one was wrong)
        ty   year that orders the card, when it differs from the map's
        yt   words shown in place of the year ("By 1860")
        tf, tt  where from and where to on the card, when the record is more exact than the map's pin
        t    the sentence
        nc   true: no Moved card
        why  the evidence, for the keeper (never shown)
homes:  keyed by "branch|era". tw = years shown on the card, ts = year that orders it (the map keeps its own s), tk = "Family tree" when every date there is
        from the tree, hook / bridge = new words, nc = no card
The same facts go to map-explore-data.js (Where we came from / Where we went) and discoveries-data.js (the miles chart).
Run tools/version_tags.py afterwards.
"""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(ROOT, 'tools/move_years_31dec.json'), encoding='utf-8'))
MOVES, HOMES = D['moves'], D['homes']
CODE = [
    ("if (!branches.includes(m.branch) || !tlInLine(m.branch, m.lines)) return;\n        const isUncertain", "if (m.nc || !branches.includes(m.branch) || !tlInLine(m.branch, m.lines)) return;   // nc: a birth, wedding or death alone is not a move\n        const isUncertain", 1),
    ("          year: m.yL,\n          title: `${m.who}: ${m.from} → ${m.to}`,", "          year: m.ty || m.yL,\n          title: `${m.who}: ${m.tf || m.from} → ${m.tt || m.to}`,", 1),
    ("rest: m.yA && m.yA !== m.yL ? 'arrived ' + m.yA : ''", "yt: m.yt, rest: !m.yt && m.yA && m.yA !== m.yL ? 'there by ' + m.yA : ''", 1),
    ("`}\">${it.year}</span>", "`}\">${it.yt || it.year}</span>", 1),   # the old Compact row went when tools/timeline_decades_31dec.py drew the list
    ("const yrStr = arc.yL === arc.yA ?", "const yrStr = arc.yt && !arc.ta ? arc.yt : arc.yL === arc.yA ?", 1),
    ("if (!branches.includes(e.branch) || !tlInLine(e.branch, e.lines)) return;", "if (e.nc || !branches.includes(e.branch) || !tlInLine(e.branch, e.lines)) return;", 1),
    ("place: e.era, category: tag(e.branch, e.lines), kl: 'Lived here', rest: tlRest(e.era, e.s),", "place: e.tw || e.era, category: tag(e.branch, e.lines), kl: e.tk || 'Lived here', rest: tlRest(e.tw || e.era, e.ts || e.s),", 1),
    ("items.push({ year: e.s, title: e.loc,", "items.push({ year: e.ts || e.s, title: e.loc,", 1),
    ("<b>Dashed edge:</b> from a family tree.", "<b>Dashed edge:</b> an approximate date, or a family tree with no other source.", 1),
]
A, B = "{ y: m.yL || m.yA || null, n: w", "{ y: m.yA || m.yL || null, n: w"
A1, B1 = "{ y: m.yt ? null : m.yL || m.yA || null, n: w", "{ y: m.yt ? null : m.yA || m.yL || null, n: w"
NEW = "{ y: moveYear(m, %s), d: m.nc ? undefined : m.yt, n: w"
out = {}
def read(p): return out.get(p) or open(os.path.join(ROOT, p), encoding='utf-8').read()
def code(p, pairs):
    s = read(p)
    for a, b, n in pairs:
        if s.count(b) == n: continue
        assert s.count(a) == n, (p, a, s.count(a))
        s = s.replace(a, b)
    out[p] = s
def moveyear(m, y, to=False): return m['ta'] if to and m.get('ta') else None if m.get('nc') or str(m.get('yt', '')).startswith('After') else m.get('ty') or y

code('storymap.html', CODE)
s = read('tools/map_explore_15dec.js')
if 'moveYear(' not in s:
    for olds, k in (((A, A1), 'm.yL || m.yA'), ((B, B1), 'm.yA || m.yL')):
        o = [x for x in olds if x in s]; assert len(o) == 1, olds
        s = s.replace(o[0], NEW % k)
    s = s.replace("MIG.forEach((m) => {\n", "const moveYear = (m, y) => (m.nc || /^After/.test(m.yt || '') ? null : m.ty || y || null);   // tools/move_years_31dec.py\nMIG.forEach((m) => {\n", 1)
    assert 'const moveYear' in s
out['tools/map_explore_15dec.js'] = s

# ---- storymap.html rows
L = read('storymap.html').split('\n'); done, homes, ROW = set(), set(), {}
def field(l, k):
    m = re.search(r'\b%s"?: ?([\'"])((?:\\.|(?!\1).)*)\1' % k, l); return m[2] if m else ''
def num(l, k):
    m = re.search(r'\b%s"?: ?(-?[\d.]+)' % k, l); return float(m[1]) if m else None
def put(l, k, v, js, after):
    """set or add field k right after the field that `after` matches"""
    l = re.sub(r', ?"?\b%s"?: ?(?:([\'"])(?:\\.|(?!\1).)*\1|true|\d+)' % k, '', l)
    if v in (None, ''): return l
    q = json.dumps(v, ensure_ascii=False) if js or not isinstance(v, str) else "'" + v.replace("'", "\\'") + "'"
    m = re.search(after, l); assert m, (k, l[:80])
    return l[:m.end()] + (', "%s": %s' if js else ', %s: %s') % (k, q) + l[m.end():]
for i, l in enumerate(L):
    m = re.search(r"\bid\"?: ?['\"]([\w-]+)['\"], \"?branch", l)
    if m and re.search(r'\byL"?:', l):
        r = MOVES.get(m[1])
        if r:
            js = '"yL"' in l
            if r.get('y'): l = re.sub(r'(\byL"?: ?)\d+(, ?"?yA"?: ?)\d+', lambda g: g[1] + str(r['y']) + g[2] + str(r['y']), l)
            for k in ('nc', 'tt', 'tf', 'yt', 'ta', 'ty'): l = put(l, k, r.get(k), js, r'\byA"?: ?\d+')
            if r.get('t'):
                assert '"' not in r['t'] and "'" not in r['t'], m[1]
                for f in ('storyNote', 'tl'): l = re.sub(r'(\b%s"?: ?)([\'"])(?:\\.|(?!\2).)*\2' % f, lambda g: g[1] + g[2] + r['t'] + g[2], l)
            L[i] = l; done.add(m[1])
        ROW[m[1]] = l
        continue
    if re.search(r'\bera"?: ?[\'"]', l) and re.search(r'\bloc"?: ?[\'"]', l):
        key = field(l, 'branch') + '|' + field(l, 'era'); r = HOMES.get(key)
        if not r: continue
        assert key not in homes, key
        js = '"era"' in l
        for k in ('nc', 'tk', 'ts', 'tw'): l = put(l, k, r.get(k), js, r'\bera"?: ?([\'"])(?:\\.|(?!\1).)*\1')
        for k in ('hook', 'bridge'):
            if r.get(k): l, n = re.subn(r'(\b%s"?: ?)([\'"])(?:\\.|(?!\2).)*\2' % k, lambda g: g[1] + g[2] + r[k] + g[2], l); assert n == 1
        L[i] = l; homes.add(key)
assert done == set(MOVES), set(MOVES) - done
assert homes == set(HOMES), set(HOMES) - homes
out['storymap.html'] = '\n'.join(L)

# ---- the map's two move layers
s = read('map-explore-data.js'); a = s.index('var S = ') + 8; S, n = json.JSONDecoder().raw_decode(s[a:])
r4 = lambda x: ('%.4f' % x).rstrip('0').rstrip('.')
for lay in S:
    if lay['id'] not in ('x-from', 'x-to'): continue
    f = lay['id'] == 'x-from'
    J = {j['id']: j for j in lay['journeys']}
    for mid, r in MOVES.items():
        l = ROW[mid]
        if field(l, 'st') == 'held': continue
        jid = lay['id'] + (':f' if f else ':t') + ','.join(r4(num(l, k)) for k in (('fLat', 'fLng') if f else ('tLat', 'tLng')))
        far = ('to ' + field(l, 'to')) if f else ('from ' + field(l, 'from'))
        hit = [x for x in J[jid]['rows'] if x.get('n') == field(l, 'who').strip() and x['t'] == far]
        assert len(hit) == 1, (mid, jid, far, len(hit), [(x.get('n'), x['t']) for x in J[jid]['rows']])
        x = hit[0]; x.pop('d', None)
        x['y'] = moveyear(r, int(num(l, 'yL' if f else 'yA')), not f)
        if r.get('ta') and not f: x['d'] = str(r['ta'])
        elif r.get('yt') and not r.get('nc'): x['d'] = r['yt']
    for j in lay['journeys']:
        ys = [x['y'] for x in j['rows'] if x['y']]
        j['rows'].sort(key=lambda x: x['y'] or 9999)
        j['y0'] = min(ys) if ys else None; j['y1'] = max(ys) if ys else 0
        ds = [x.get('d') for x in j['rows']]
        j['when'] = (ds[0] or '') if len(ds) == 1 and ds[0] else '' if not ys else str(ys[0]) if min(ys) == max(ys) else '%d to %d' % (min(ys), max(ys))
    lay['journeys'].sort(key=lambda j: j['y0'] or 9999)
out['map-explore-data.js'] = s[:a] + json.dumps(S, ensure_ascii=False, separators=(',', ':')) + s[a + n:]

# ---- the miles chart on Discoveries
s = read('discoveries-data.js'); a = s.index('DISCOVERY_MOVES=') + 16; M, n = json.JSONDecoder().raw_decode(s[a:])
for mid, r in MOVES.items():
    l = ROW[mid]; hit = [m for m in M if m[3] == field(l, 'from') and m[4] == field(l, 'to') and m[5].strip() == field(l, 'who').strip()]
    assert len(hit) <= 1, (mid, hit)
    if not hit: continue
    if r.get('nc'): M.remove(hit[0])
    else: hit[0][1] = r.get('ty') or int(num(l, 'yL'))
M.sort(key=lambda m: m[1])
out['discoveries-data.js'] = s[:a] + json.dumps(M, ensure_ascii=False, separators=(',', ':')) + s[a + n:]

stale = [p for p, t in out.items() if t != open(os.path.join(ROOT, p), encoding='utf-8').read()]
if '--check' in sys.argv:
    print('out of date: ' + ', '.join(stale) if stale else 'move years up to date'); sys.exit(bool(stale))
for p in stale: open(os.path.join(ROOT, p), 'w', encoding='utf-8').write(out[p])
print('wrote', stale, '|', sum(1 for r in MOVES.values() if r.get('nc')), 'moves off the Timeline')
