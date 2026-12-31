"""Map of moves check: no move reaches a visitor's map unless the data agrees with itself.

Halley, 13 Dec 2026: a Berg move was drawn from Roseburg, Oregon (a Georgeson place) because the
StoryMap's ROUTES pointed at the wrong stop after a stop was added to ALL_ERAS. "Please make sure
we apply a rule where this does not happen to our customers." Rule: handbook
standards/map-of-moves-place-integrity.md. Same file in all three archives. Run from the archive root:

    python3 tools/storymap/check_moves.py            # report; exit 1 on any ERROR
    python3 tools/storymap/check_moves.py --repair   # also fix a uniform index shift, if that is all it is

Checks
  E1  every route stop points at a stop of the same branch whose years include the stop's year
  E2  every ocean-crossing record points at a stop of its own branch
  E3  a stop's map point agrees with its place record (ERA_PLACE -> the place list), within 10 km
  E4  a dot lies inside the county, state or country its own name gives (outlines.json, 5 km of slack at borders)
  E5  two places with different names never stand on one spot (same_spot.json lists the pairs that really are one place)
  E6  the map of all branches draws every stop at its own place, never at a neighbour's (OV_LOCAL_KM 3 or less)
  W1  a move jumps between the Americas and the Old World and no crossing record covers it
  W2  a stop sits more than 2,500 km from every other stop of its branch (a lone place: check the geocode)
E4 to E6 were added 31 Dec 2026: Lisbon, North Dakota stood on Fargo and Owsley County, Kentucky on Hawkins County, Tennessee.
  W3  a name gives a county or country that has no outline yet (run outlines_build.py)
Errors stop a release. Warnings go to the keeper: confirm with a source, or hold the move back.
"""
import json, math, pathlib, re, subprocess, sys

P = pathlib.Path('storymap.html')
HERE = pathlib.Path(__file__).resolve().parent
STATES = dict(x.split(':') for x in ('AL:Alabama AK:Alaska AZ:Arizona AR:Arkansas CA:California CO:Colorado CT:Connecticut DE:Delaware FL:Florida '
    'GA:Georgia HI:Hawaii ID:Idaho IL:Illinois IN:Indiana IA:Iowa KS:Kansas KY:Kentucky LA:Louisiana ME:Maine MD:Maryland MA:Massachusetts MI:Michigan '
    'MN:Minnesota MS:Mississippi MO:Missouri MT:Montana NE:Nebraska NV:Nevada NH:New_Hampshire NJ:New_Jersey NM:New_Mexico NY:New_York '
    'NC:North_Carolina ND:North_Dakota OH:Ohio OK:Oklahoma OR:Oregon PA:Pennsylvania RI:Rhode_Island SC:South_Carolina SD:South_Dakota TN:Tennessee '
    'TX:Texas UT:Utah VT:Vermont VA:Virginia WA:Washington WV:West_Virginia WI:Wisconsin WY:Wyoming QC:Quebec AB:Alberta ON:Ontario').replace('_', '~').split())
STATES = {k: v.replace('~', ' ') for k, v in STATES.items()}
PLAIN = set('county counties co township townships twp town city of the and near in north south new york west east parish municipality district colony area branch farm territory united states'.split())


def grab(s, name):
    i = s.find('const ' + name + ' = ')
    if i < 0:
        return None, None
    j = s.index('=', i) + 1
    while s[j] == ' ':
        j += 1
    depth, k, q = 0, j, None
    while k < len(s):
        c = s[k]
        if q:
            if c == '\\':
                k += 2
                continue
            if c == q:
                q = None
        elif c in '\'"`':
            q = c
        elif c in '[{':
            depth += 1
        elif c in ']}':
            depth -= 1
            if depth == 0:
                break
        k += 1
    return s[j:k + 1], (j, k + 1)


def js_eras(text):
    """ALL_ERAS is a JS literal (unquoted keys): node reads it."""
    out = subprocess.run(['node', '-e', 'let d="";process.stdin.on("data",c=>d+=c).on("end",()=>{const E=eval("("+d+")");'
                          'process.stdout.write(JSON.stringify(E.map(e=>({branch:e.branch,loc:e.loc,lines:e.lines,s:e.s,e:e.e,lat:e.lat,lng:e.lng}))))})'],
                         input=text, capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))


def americas(lng):
    return lng is not None and lng < -25


def fits(E, g, b, y):
    e = E[g] if g is not None and 0 <= g < len(E) else None
    return bool(e) and e['branch'] == b and e['s'] is not None and e['s'] - 1 <= y <= (e['e'] or 9999) + 1


def js(s, name):
    t, _ = grab(s, name)
    if not t:
        return []
    out = subprocess.run(['node', '-e', 'let d="";process.stdin.on("data",c=>d+=c).on("end",()=>process.stdout.write(JSON.stringify(eval("("+d+")"))))'],
                         input=t, capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def named_places(s):
    """Every place name the map puts on a spot: (where it comes from, name, lat, lng)."""
    out = [('stop %d' % i, e['loc'], e['lat'], e['lng']) for i, e in enumerate(js_eras(grab(s, 'ALL_ERAS')[0]))]
    for m in js(s, 'ALL_MIGRATIONS'):
        out += [('move %s from' % m['id'], m.get('from'), m.get('fLat'), m.get('fLng')), ('move %s to' % m['id'], m.get('to'), m.get('tLat'), m.get('tLng'))]
    out += [('story %s' % x.get('title'), x.get('mp') or x.get('place'), (x.get('ll') or [None])[0], (x.get('ll') or [None, None])[1]) for x in js(s, 'FAMILY_LORE')]
    out += [('place %s' % p['id'], p['n'], p.get('lat'), p.get('lng')) for p in js(s, 'PH')]
    return [x for x in out if x[1] and x[2] is not None and x[3] is not None]


def regions(name):
    """The county and state, or the country, that a place name gives."""
    ps = [x.strip() for x in re.split(r'[,;]', re.sub(r'\s*\([^)]*\)', '', name)) if x.strip()]
    last = STATES.get(ps[-1], ps[-1])
    if last not in STATES.values():
        return [last]
    cs = [m.group(1) for p in ps[:-1] for m in [re.match(r"^([A-Z][\w.' ]+?) (?:County|Co\.)$", p)] if m]
    return [last] + ['%s County, %s' % (c, last) for c in cs]


def outside_km(rings, lat, lng):
    """0 inside the outline, else the distance to its nearest edge."""
    inside, best, kx = False, 1e9, 111.2 * math.cos(math.radians(lat))
    for r in rings:
        for (x1, y1), (x2, y2) in zip(r, r[1:]):
            if (y1 > lat) != (y2 > lat) and lng < (x2 - x1) * (lat - y1) / (y2 - y1) + x1:
                inside = not inside
            ax, ay, bx, by = (x1 - lng) * kx, (y1 - lat) * 111.2, (x2 - lng) * kx, (y2 - lat) * 111.2
            dx, dy = bx - ax, by - ay
            t = max(0, min(1, -(ax * dx + ay * dy) / ((dx * dx + dy * dy) or 1)))
            best = min(best, math.hypot(ax + t * dx, ay + t * dy))
    return 0 if inside else best


def words(name):
    n = re.sub(r'[^\w ]', ' ', name.lower())
    return {w for w in n.split() if w not in PLAIN}


def county_of(a, b):
    """A county name stands on one of its own towns: 'Ransom County, North Dakota' and 'Lisbon, ND'."""
    return bool(re.search(r'Count(y|ies)\b', a.split(',')[0] + ' ' + a.split(',')[-2 if ',' in a else 0])) and regions(a)[0] == regions(b + ('' if ',' in b else ', ' + regions(a)[0]))[0]


def check_spots(s):
    errs, warns, lines = [], [], json.loads((HERE / 'outlines.json').read_text(encoding='utf-8'))
    f = P.parent / 'tools/storymap/same_spot.json'
    same = [set(x['names']) for x in json.loads(f.read_text(encoding='utf-8'))] if f.exists() else []
    spots, places = {}, named_places(s)
    for src, n, la, lo in places:
        for k in regions(n):
            if k not in lines:
                if ' County, ' in k:
                    warns.append(f'W3 {src}: no outline for {k}')
                continue
            d = outside_km(lines[k], la, lo)
            if d > 5:
                errs.append(f"E4 {src} '{n[:50]}' is drawn {d:.0f} km outside {k}")
        spots.setdefault((round(la, 3), round(lo, 3)), {}).setdefault(n, src)
    for at, names in spots.items():
        ns = sorted(names)
        for i, a in enumerate(ns):
            for b in ns[i + 1:]:
                fa, fb = words(re.split('[,(]', a)[0]), words(re.split('[,(]', b)[0])
                if fa and fb and not (fa & words(b)) and not (fb & words(a)) and not county_of(a, b) and not county_of(b, a) and not any({a, b} <= x for x in same):
                    errs.append(f"E5 '{a[:44]}' ({names[a]}) and '{b[:44]}' ({names[b]}) stand on one spot {at}")
    m = re.search(r'const OV_LOCAL_KM = ([\d.]+);', s)
    if m and float(m.group(1)) > 3:
        errs.append(f'E6 the map of all branches draws a stop up to {m.group(1)} km from its own place')
    return errs, warns


def check(s):
    errs, warns = [], []
    et, _ = grab(s, 'ALL_ERAS')
    rt, _ = grab(s, 'ROUTES')
    if not et or not rt:
        return ['storymap.html: ALL_ERAS or ROUTES not found'], [], None, None
    E, R = js_eras(et), json.loads(rt)
    for k, stops in R.items():
        b = k.split('|')[0]
        for st in stops:
            if not fits(E, st['g'], b, st['y']):
                e = E[st['g']] if 0 <= st['g'] < len(E) else {}
                errs.append(f"E1 {k}: stop {st['g']} ({st['y']}) points at {e.get('branch')} '{(e.get('loc') or '?')[:40]}'")
    ct, _ = grab(s, 'CROSSINGS')
    keys = re.findall(r"'(\w+)\|(\w+)\|(\d+)'\s*:", ct or '')
    for b, l, g in keys:
        g = int(g)
        if not (0 <= g < len(E) and E[g]['branch'] == b):
            errs.append(f"E2 crossing {b}|{l}|{g}: stop {g} is not a {b} stop")
    covered = {(b, l, int(g)) for b, l, g in keys}
    pt, _ = grab(s, 'PH')
    ept, _ = grab(s, 'ERA_PLACE')
    if pt and ept:
        places = {p['id']: p for p in json.loads(pt)}
        for gi, (pid, _n) in json.loads(ept).items():
            e, p = E[int(gi)] if int(gi) < len(E) else None, places.get(pid)
            if e and p and e['lat'] is not None and p.get('lat') is not None:
                d = km((e['lat'], e['lng']), (p['lat'], p['lng']))
                if d > 10:
                    errs.append(f"E3 stop {gi} '{(e['loc'] or '')[:40]}' is {d:.0f} km from its place record {pid}")
    for k, stops in R.items():
        b, l = k.split('|')
        for st in stops:
            if st.get('f') is None or not fits(E, st['g'], b, st['y']):
                continue
            a, z = E[st['f']], E[st['g']]
            if americas(a['lng']) != americas(z['lng']) and (b, l, st['g']) not in covered:
                warns.append(f"W1 {k}: {(a['loc'] or '')[:30]} -> {(z['loc'] or '')[:30]} crosses an ocean with no crossing record (drawn faint; confirm or hold)")
    for i, e in enumerate(E):
        if e['lat'] is None:
            continue
        others = [km((e['lat'], e['lng']), (o['lat'], o['lng'])) for j, o in enumerate(E) if j != i and o['branch'] == e['branch'] and o['lat'] is not None]
        if others and min(others) > 2500:
            warns.append(f"W2 stop {i} '{(e['loc'] or '')[:40]}' is {min(others):.0f} km from every other {e['branch']} stop: check the place")
    e, w = check_spots(s)
    return errs + e, warns + w, E, R


def repair(s, E, R):
    """Fix a uniform shift (a stop was added to ALL_ERAS and ROUTES/CROSSINGS were not renumbered)."""
    for d in (1, -1):
        for K in range(len(E)):
            sh = lambda g: g + d if g is not None and g >= K else g
            if all(fits(E, sh(st['g']), k.split('|')[0], st['y']) for k, v in R.items() for st in v):
                R2 = {k: [dict(st, g=sh(st['g']), f=sh(st['f'])) for st in v] for k, v in R.items()}
                _, (a, b) = grab(s, 'ROUTES')
                s = s[:a] + json.dumps(R2, separators=(',', ':')) + s[b:]
                ct, (c0, c1) = grab(s, 'CROSSINGS')
                ct = re.sub(r"'(\w+)\|(\w+)\|(\d+)'(\s*:)", lambda m: f"'{m.group(1)}|{m.group(2)}|{sh(int(m.group(3)))}'{m.group(4)}", ct)
                s = s[:c0] + ct + s[c1:]
                return s, f'shifted every stop index >= {K} by {d:+d}'
    return None, 'no uniform shift explains it: fix by hand'


def main():
    s = P.read_text(encoding='utf-8')
    errs, warns, E, R = check(s)
    if errs and '--repair' in sys.argv and E:
        s2, how = repair(s, E, R)
        print('repair:', how)
        if s2:
            P.write_text(s2, encoding='utf-8')
            s = s2
            errs, warns, E, R = check(s)
    for x in errs:
        print('ERROR', x)
    for x in warns:
        print('WARN ', x)
    print(f'check_moves: {len(errs)} errors, {len(warns)} warnings')
    sys.exit(1 if errs else 0)


if __name__ == '__main__':
    main()
