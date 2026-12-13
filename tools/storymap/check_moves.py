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
  E3  a stop's map point agrees with its place record (ERA_PLACE -> the place list), within 75 km
  W1  a move jumps between the Americas and the Old World and no crossing record covers it
  W2  a stop sits more than 2,500 km from every other stop of its branch (a lone place: check the geocode)
Errors stop a release. Warnings go to the keeper: confirm with a source, or hold the move back.
"""
import json, math, pathlib, re, subprocess, sys

P = pathlib.Path('storymap.html')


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
                if d > 75:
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
    return errs, warns, E, R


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
