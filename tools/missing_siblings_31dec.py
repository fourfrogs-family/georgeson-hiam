#!/usr/bin/env python3
"""Brothers, sisters and children the family sheet has as died and shareable, but the Wheel's cards left out
(31 Dec 2026: Irene Rosenow was in two stories and on no card). Adds each to the parents' Children and to the
Siblings of their brother or sister on the Wheel, in every wheel*.html that lists relatives.
Only people the master sheet marks Living = No and Share publicly = Yes are listed here.
    python3 -I tools/missing_siblings_31dec.py            # from the repo root; safe to run again
    python3 -I tools/missing_siblings_31dec.py --check    # exit 1 if anyone is missing
Then: tools/whole_family_from_wheel.py, tools/site_search_26dec.js, tools/version_tags.py (last).
"""
import glob, json, re, sys
# (name on the card, years, parents' person IDs)
ADD = [
    ('Irene Annie Rosenow', '1937–1978', ['P010', 'P011']),
    ('Lester E. Dailey', '1915–1998', ['P016', 'P017']),
    ('Evelyn M. Dailey', '1926–2017', ['P016', 'P017']),   # Halley, 1 Jan 2027: has died
    ('Else (Rajman) Klante', 'b. 1911', ['P020']),
    ('Emily (Zbytovsky) Person', 'b. 1901', ['P046', 'P047']),
    ('Edward Zbytovsky', '1908–1909', ['P046', 'P047']),
    ('Ruth Dean', 'b. 1793', ['P070', 'P071']),
    ('James Dean', 'b. 1794', ['P070', 'P071']),
    ('Sally Dean', 'b. 1796', ['P070', 'P071']),
    ('Amelia Dean', 'b. 1798', ['P070', 'P071']),
    ('Elkanah Dean', 'b. 1801', ['P070', 'P071']),
    ('Harriet Dean', 'b. 1803', ['P070', 'P071']),
    ('Juliana Dean', 'b. 1808', ['P070', 'P071']),
    ('Melindy Dean', 'b. 1813', ['P070', 'P071']),
    ('Lucian Hoisington', 'd. 1864', ['P074', 'P075']),
    ('William Henry Hoisington', '', ['P074', 'P075']),
    ('Levi M. Hoisington', '', ['P052', 'P053']),
    ('Asahel Hoisington', '1738–1755', ['P082', 'P083']),
    ('Asahel Hoisington', 'b. 1749', ['P082', 'P083']),
]


def grab(t, name):
    m = re.search(r'const ' + name + r' = ', t)
    if not m: return None, 0, 0
    o, n = json.JSONDecoder().raw_decode(t[m.end():])
    return o, m.end(), m.end() + n


def born(e):
    m = re.search(r'\d{4}', e.get('y') or '')
    return int(m.group()) if m and not (e.get('y') or '').startswith('d.') else 9999


def put(fam, key, group, entry):
    lst = fam.setdefault(key, {}).setdefault(group, [])
    if any(e['n'] == entry['n'] and e.get('y', '') == entry['y'] for e in lst): return 0
    at = next((i for i, e in enumerate(lst) if born(e) > born(entry)), len(lst))
    lst.insert(at, entry)
    return 1


bad = 0
for f in sorted(glob.glob('wheel*.html')):
    t = open(f, encoding='utf-8').read()
    A, _, _ = grab(t, 'ANCESTORS')
    fam, a, b = grab(t, 'FAMILY')
    if not A or fam is None: continue
    before, n = t[a:b], 0
    for name, y, parents in ADD:
        for k, p in list(A.items()):
            if p.get('private') or p.get('pid') not in parents: continue
            child = str(int(k) // 2) if str(int(k) // 2) in A else None
            if child and not A[child].get('private'):
                c = A[child]
                if not fam.get(k, {}).get('k'):   # a new list starts with the child who is on the Wheel
                    fam.setdefault(k, {})['k'] = [{'n': c['name'], 'y': re.sub(r'\s*[–-]\s*', '–', c.get('lifespan') or ''), 'a': int(child)}]
                n += put(fam, child, 's', {'n': name, 'y': y})
            n += put(fam, k, 'k', {'n': name, 'y': y})
    if not n: print(f, 'ok'); continue
    bad += n
    if '--check' in sys.argv: print(f, n, 'missing'); continue
    fam = dict(sorted(fam.items(), key=lambda x: int(x[0])))
    sep = (',', ':') if ', "' not in before[:200] else (', ', ': ')
    open(f, 'w', encoding='utf-8').write(t[:a] + json.dumps(fam, ensure_ascii=False, separators=sep) + t[b:])
    print(f, n, 'entries added')
if '--check' in sys.argv and bad: sys.exit(1)
