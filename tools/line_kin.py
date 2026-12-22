#!/usr/bin/env python3
"""A family line also holds its relatives (Halley, 22 Dec 2026: "Yes yes yes").

Adds a "kin" list to each line in family-lines-data.js: the line's direct ancestors' other descendants (brothers, sisters
and their families) plus their spouses. Each relative is placed under their NEAREST direct ancestor, found by walking
up verified parent links only; they join every line that ancestor is on. Read by explore.js v1.1.18 (FFLines / FFExplore).

Rules (C1 22 Dec, from Halley's yes):
- A parent link counts only when the People tab's "Link to parents: proof" starts with Proven or Probable (and, where
  the sheet has it, the working rating does not say Unproven; "Not assessed" is no verdict). "Probable for father"
  vouches for the father only; "... mother unproven" / "mother not
  established" drops the mother; the same for the father. Tree-only links never count, and surnames are never used.
- Direct ancestors are the Wheel's people (wheel.html "ahn" entries), private ones included. A relative whose nearest
  direct ancestor is on no line (the home person, their parents) joins no line, so the home person's brothers and
  sisters never narrow a line.
- Only people the sheet marks Living? = No and not Share publicly? = No are added, and only ids this archive already
  publishes on a served page (never a new id in public code). The file gets ids only: no names, notes or sources.

Input: the master sheet's People tab exported as CSV (keep it out of the repo). Columns are found by header text.
Usage: python3 tools/line_kin.py People.csv [--check]
  --check: change nothing; exit 1 if family-lines-data.js would change.
"""
import csv, json, os, re, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, 'family-lines-data.js')


def col(h, *names):
    for n in names:
        for i, x in enumerate(h):
            if x.strip().lower().startswith(n.lower()):
                return i
    return -1


def ids(cell):
    return re.findall(r'\bP\d{3,}\b', cell or '')


def verified(proof, rating):
    """(father ok, mother ok) for one person's link to their parents."""
    p, r = (proof or '').strip().lower(), (rating or '').strip().lower()
    if not re.match(r'(proven|probable)\b', p):
        return False, False
    if r and re.match(r'(unproven|tree)', r):   # "Not assessed" is no verdict: the proof column decides
        return False, False
    fa = mo = True
    for t in (p, r):
        if re.search(r'mother (unproven|not established|unknown)', t): mo = False
        if re.search(r'father (unproven|not established|unknown)', t): fa = False
    if 'for father' in p and 'for mother' not in p: mo = False   # "Probable for father: ..." vouches for the father only
    if 'for mother' in p and 'for father' not in p: fa = False
    return fa, mo


def published():
    seen = set()
    for f in os.listdir(HERE):
        if not re.search(r'\.(html|js)$', f) or f == 'family-lines-data.js' or 'trial' in f or re.match(r'wheel-[0-9a-f]{12}\.html$', f):
            continue
        seen.update(re.findall(r'\bP\d{3,}\b', open(os.path.join(HERE, f), encoding='utf-8').read()))
    return seen


def main(src, check=False):
    rows = list(csv.reader(open(src, newline='', encoding='utf-8')))
    h = rows[0]
    iid, iliv, ishare = col(h, 'Person ID'), col(h, 'Living?'), col(h, 'Share publicly?')
    ifa, imo, isp, iosp = col(h, 'Father ID'), col(h, 'Mother ID'), col(h, 'Spouse ID'), col(h, 'Other spouse IDs')
    iproof, irate = col(h, 'Link to parents: proof'), col(h, 'Working rating for the link to parents')
    if min(iid, iliv, ifa, imo, isp, iproof) < 0:
        sys.exit('People CSV is missing a needed column')
    g = lambda r, i: r[i].strip() if 0 <= i < len(r) else ''
    P = {}
    for r in rows[1:]:
        pid = g(r, iid)
        if not re.match(r'P\d{3,}$', pid): continue
        fa_ok, mo_ok = verified(g(r, iproof), g(r, irate))
        P[pid] = {
            'par': ([g(r, ifa)] if fa_ok and g(r, ifa) else []) + ([g(r, imo)] if mo_ok and g(r, imo) else []),
            'sp': ids(g(r, isp)) + ids(g(r, iosp)),
            'ok': g(r, iliv).lower().startswith('no') and g(r, ishare).lower() != 'no',
        }
    for pid, x in list(P.items()):   # a spouse link is one link, read from either side
        for s in x['sp']:
            if s in P and pid not in P[s]['sp']: P[s]['sp'].append(pid)

    src_js = open(DATA, encoding='utf-8').read()
    head, body = src_js.split('window.FF_LINES_DATA = ', 1)
    D = json.loads(body.rstrip().rstrip(';'))
    wheel = open(os.path.join(HERE, 'wheel.html'), encoding='utf-8').read()
    direct = set(re.findall(r'"ahn": ?\d+, ?"gen": ?\d+, ?"pid": ?"(P\d+)"', wheel))
    lines_of = {}
    for b in D['branches']:
        for ln in b.get('lines', []):
            for p in ln.get('pids', []):
                direct.add(p); lines_of.setdefault(p, set()).add((b['key'], ln['key']))
    pub = published()

    def nearest(pid):   # the closest generation up that holds a direct ancestor, by verified links only
        level, seen = [pid], {pid}
        while level:
            up = []
            for q in level:
                for par in P.get(q, {}).get('par', []):
                    if par not in seen: seen.add(par); up.append(par)
            hit = [q for q in up if q in direct]
            if hit: return hit
            level = up
        return []

    kin = {}
    def place(pid, keys):
        for k in keys: kin.setdefault(k, set()).add(pid)
    placed = {}
    for pid in P:
        if pid in direct: continue
        keys = set()
        for a in nearest(pid): keys |= lines_of.get(a, set())
        if keys: placed[pid] = keys
    for pid, keys in list(placed.items()):   # their husbands and wives go with them
        for s in P[pid]['sp']:
            if s not in direct: placed.setdefault(s, set()).update(keys)
    for pid, keys in placed.items():
        if P.get(pid, {}).get('ok') and pid in pub: place(pid, keys)

    n = 0
    for b in D['branches']:
        for ln in b.get('lines', []):
            k = sorted(kin.get((b['key'], ln['key']), set()), key=lambda x: int(x[1:]))
            if k: ln['kin'] = k; n += len(k)
            else: ln.pop('kin', None)
            print(f"{b['key']}|{ln['key']}: {len(ln.get('pids', []))} ancestors, {len(k)} relatives")
    out = head + 'window.FF_LINES_DATA = ' + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + ';\n'
    if check:
        same = out == src_js
        print('unchanged' if same else 'would change'); sys.exit(0 if same else 1)
    open(DATA, 'w', encoding='utf-8').write(out)
    print(f'{n} line places written')


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if not a: sys.exit(__doc__)
    main(a[0], '--check' in sys.argv)
